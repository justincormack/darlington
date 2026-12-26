"""Generate or replay a Pop32 certificate. Run from the repository root."""
import argparse, hashlib, io, json, os, pathlib, subprocess, sys, tempfile, time
import capstone as cs
from capstone.x86 import X86_OP_MEM, X86_OP_IMM, X86_OP_REG
import elftools
from elftools.elf.elffile import ELFFile

P = pathlib.Path
HERE = P(__file__).resolve().parent
BUILD = HERE.parents[2] / '.lake/e32/kernel'
BUILD.mkdir(parents=True, exist_ok=True)
MODEL = HERE / 'Pop32.lean'
def sha(data):
    return hashlib.sha256(data).hexdigest()

def require(condition, message):
    if not condition:
        raise ValueError(message)

def image(path, symbol, scan, start):
    data = path.read_bytes()
    elf = ELFFile(io.BytesIO(data))
    require(elf['e_machine']=='EM_X86_64' and elf.little_endian and elf['e_type']=='ET_DYN', 'ELF')
    def read(va, size, flags):
        loads = [s for s in elf.iter_segments() if s['p_type']=='PT_LOAD'
                 and s['p_vaddr'] < va+size and va < s['p_vaddr']+s['p_memsz']]
        require(len(loads)==1, 'ambiguous mapping')
        s = loads[0]
        off = va - s['p_vaddr']
        require(s['p_flags']==flags and 0<=off and off+size<=s['p_filesz'], 'permissions / bounds')
        return s.data()[off:off+size]
    syms = elf.get_section_by_name('.dynsym').get_symbol_by_name(symbol)
    require(syms and len(syms)==1, 'symbol')
    addr, size = syms[0]['st_value'], syms[0]['st_size']
    if not size:
        t = elf.get_section_by_name('.text')
        size = t['sh_addr']+t['sh_size']-addr
    md = cs.Cs(cs.CS_ARCH_X86, cs.CS_MODE_64)
    md.detail = True
    ins = list(md.disasm(read(addr, size, 5), addr))
    def relative(i):
        return i.address-addr
    def branch(i):
        return i.mnemonic.startswith('j') and i.operands[0].type==X86_OP_IMM
    if start is None:
        targets = [i.operands[0].imm-addr for i in ins if branch(i)
                   and i.operands[0].imm<i.address and any(
                       j.mnemonic=='vpsadbw' and i.operands[0].imm<=j.address<i.address for j in ins)]
        require(targets, 'no SAD back edge')
        start = targets[0]
    stop = next((relative(i) for i in ins if branch(i) and i.operands[0].imm==addr+start), None)
    require(stop is not None and any(relative(i)==start for i in ins), 'no matching back edge')
    ops, constants, raw, loads = [], {}, [], []
    def reg(o, kind='ymm'):
        require(o.type==X86_OP_REG, 'not register')
        name = md.reg_name(o.reg)
        require(name.startswith(kind) and int(name[3:])<16, 'register width')
        return int(name[3:])
    def vex(i):
        require(i.bytes[0] in (0xc4,0xc5), 'non-VEX')
    for i in ins:
        if relative(i)>=stop:
            break
        m, o = i.mnemonic, i.operands
        if relative(i)<start:
            if not o or o[0].type!=X86_OP_REG or not md.reg_name(o[0].reg).startswith(('xmm','ymm')):
                continue
            d = int(md.reg_name(o[0].reg)[3:])
            constants.pop(d,None)
            if m in ('vpxor','vxorps','vxorpd') and o[1].reg==o[2].reg and o[2].type==X86_OP_REG:
                vex(i)
                constants[d]=['zero',relative(i)]
            elif m in ('vpbroadcastd','vpbroadcastq','vbroadcasti128','vmovdqu','vmovdqa','vmovaps','vmovups') and o[1].type==X86_OP_MEM and md.reg_name(o[1].mem.base)=='rip' and not o[1].mem.segment and md.reg_name(o[0].reg).startswith('ymm'):
                vex(i)
                va = i.address+i.size+o[1].mem.disp
                b = read(va,o[1].size,4)
                full = b*(32//len(b))
                for name, value in [('mask',bytes([15])*32), ('tab',bytes(k.bit_count() for k in range(16))*2)]:
                    if full==value:
                        constants[d] = [name,relative(i),va,b.hex()]
            continue
        raw.append([relative(i),bytes(i.bytes).hex(),m,i.op_str])
        if m in ('add','sub','cmp','dec','inc','lea','nop','test','and','mov'):
            require(m=='nop' or all(t.type!=X86_OP_MEM for t in o), 'scalar memory')
            ops.append(['scalar',m,[md.reg_name(t.reg) for t in o if t.type==X86_OP_REG]])
            continue
        vex(i)
        if m in ('vpxor','vxorps','vxorpd') and o[1].type==o[2].type==X86_OP_REG and o[1].reg==o[2].reg:
            ops.append(['clear',reg(o[0],md.reg_name(o[0].reg)[:3])])
            continue
        d = reg(o[0])
        if m in ('vmovdqu','vmovups','vmovupd') and o[1].type==X86_OP_MEM:
            a = o[1].mem
            require(o[1].size==32 and a.base and md.reg_name(a.base)!='rip' and
                    i.addr_size==8 and not a.segment and a.disp%8==0, 'load mode')
            loads.append([md.reg_name(a.base),md.reg_name(a.index),a.scale,a.disp])
            ops.append(['load',d,a.disp])
        elif m in ('vpblendd','vpermq','vinserti128','vperm2i128','vpsrlw'):
            name, imm = {'vpblendd':('blendC0',192),'vpermq':('rot93',147),
                         'vinserti128':('ins1',1),'vperm2i128':('halves31',49),
                         'vpsrlw':('shift4',4)}[m]
            require(o[-1].type==X86_OP_IMM and o[-1].imm==imm, 'immediate '+m)
            ops.append([name,d,reg(o[1])] + ([reg(o[2],'xmm' if m=='vinserti128' else 'ymm')] if len(o)==4 else []))
        else:
            name = {'vpunpcklqdq':'interLow','vpunpckhqdq':'interHigh','vpxor':'xorQ',
                    'vpand':'andQ','vpshufb':'shuf','vpaddb':'addB','vpsadbw':'sadB','vpaddq':'addQ'}.get(m)
            require(name and len(o)==3, 'unsupported '+m)
            ops.append([name,d,reg(o[1]),reg(o[2])])
    require(loads and all(l[:3]==loads[0][:3] for l in loads), 'load base/index')
    for op in ops[:max(i for i,o in enumerate(ops) if o[0]=='load')]:
        if op[0]=='scalar' and op[1] not in ('cmp','test','nop'):
            raise ValueError('scalar update before final load')
    offset = min(l[3] for l in loads)
    for op in ops:
        if op[0]=='load':
            op[2]=(op[2]-offset)//8 + int(not scan)
    ops = [o for o in ops if o[0]!='scalar']
    require(1<=len(loads)<=32 and len(ops)<=512,'size')
    require(sorted(l[3] for l in loads)==list(range(offset,offset+len(loads)*32,32)), 'noncontiguous')
    return dict(binary=sha(data),model=sha(MODEL.read_bytes()),checker=sha(P(__file__).read_bytes()),
        contract=sha((HERE.parent/'Group.lean').read_bytes()+(HERE.parent/'contract.md').read_bytes()),
        tools=[cs.__version__,elftools.__version__,subprocess.check_output(['lean','--version'],text=True).strip()],
        symbol=symbol,addr=addr,start=start,stop=stop,scan=scan,raw=raw,ops=ops,
        const=sorted([[d]+v for d,v in constants.items()]),loads=loads,k=4*len(loads))

def produce(im):
    c = {d:name for d,name,*_ in im['const']}
    carry = next((o[3] for o in im['ops'] if o[0]=='blendC0'),None)
    needZero = set()
    r = [[['r',d,l] for l in range(4)] for d in range(16)]
    for d,name in c.items():
        if name in ('tab','mask'):
            r[d] = [[name]]*4
    if carry is not None:
        r[carry][3]=['x',0]
    outputs = set()
    for m,d,*args in im['ops']:
        if m=='load':
            v=[['x',args[0]+l] for l in range(4)]
        elif m=='clear':
            v=[['zero']]*4
        else:
            a=r[args[0]]
            if m=='rot93': v=a[3:]+a[:3]
            elif m=='shift4': v=[['shr',s] for s in a]
            else:
                b=r[args[1]]
                if m=='blendC0': v=a[:3]+b[3:]
                elif m=='ins1': v=a[:2]+b[:2]
                elif m=='halves31': v=a[2:]+b[2:]
                elif m.startswith('inter'):
                    j=int(m=='interHigh')
                    v=[a[j],b[j],a[j+2],b[j+2]]
                elif m=='shuf':
                    require(a==[['tab']]*4,'missing table')
                    v=[['shuffle',s,j] for j,s in enumerate(b)]
                else:
                    fn={'xorQ':'bxor','andQ':'band','addB':'plus','sadB':'sad','addQ':'addq'}[m]
                    if m=='sadB':
                        for source in (a,b):
                            if source[0][0]=='r' and c.get(source[0][1])=='zero':
                                needZero.add(source[0][1])
                    v=[[fn,s,t] for s,t in zip(a,b)]
        r[d]=v
        if m=='addQ':
            outputs.add(d)
    outputs = sorted(d for d in outputs if any(t[0]=='r' and t[1]==d for t in nodes(r[d][0])))
    return dict(carry=carry,zero=sorted(needZero),out=[[d,r[d]] for d in outputs])

def nodes(t):
    yield t
    for s in t[1:]:
        if isinstance(s,list):
            yield from nodes(s)

def render(im, cert):
    require(set(cert)=={'out','zero','carry'},'derivation fields')
    require(isinstance(cert['out'],list) and 0<len(cert['out'])<=16,'accumulator count')
    require(isinstance(cert['zero'],list) and all(type(z) is int for z in cert['zero']) and
            sorted(set(cert['zero']))==cert['zero'] and
            set(cert['zero'])<={d for d,n,*_ in im['const'] if n=='zero'},'zero binding')
    require(cert['carry']==next((o[3] for o in im['ops'] if o[0]=='blendC0'),None),'carry source')
    arities={'x':1,'r':2,'mask':0,'zero':0,'shr':1,'shuffle':2,'bxor':2,
             'band':2,'plus':2,'sad':2,'addq':2}
    def validate(t):
        require(isinstance(t,list) and len(t)==arities[t[0]]+1,'derivation syntax')
        if t[0] in ('x','r'):
            require(all(type(i) is int for i in t[1:]), 'index syntax')
        elif t[0]=='shuffle':
            validate(t[1])
        else:
            for child in t[1:]:
                validate(child)
    def num(i, bound=16):
        require(type(i) is int and 0<=i<bound, 'number')
        return str(i)
    def raw(t):
        if t[0]=='r' and t[1] in cert['zero']:
            return 'zero'
        m,*a=t
        if m=='x':
            return '(x '+num(a[0],im['k']+1)+')'
        if m=='r':
            return '(r '+num(a[0])+' '+num(a[1],4)+')'
        if m=='shuffle':
            return '(shuffle tab '+raw(a[0])+' '+num(a[1],4)+')'
        require(type(m) is str and m in ('mask','zero','band','shr','plus','bxor','sad','addq'), 'derivation syntax')
        return '('+m+''.join(' '+raw(s) for s in a)+')'
    def target(t,ix):
        m,*a=t
        if m=='addq':
            return '(addq '+target(a[0],ix)+' '+target(a[1],ix)+')'
        if m=='r':
            incoming.append(a)
            return raw(t)
        require(m=='sad','expected SAD')
        operand=next(s for s in nodes(t) if s[0] in ('x','bxor'))
        if im['scan']:
            require(operand[0]=='x','scan')
            ix.append(operand[1])
        else:
            require(operand[0]=='bxor' and all(s[0]=='x' for s in operand[1:]),'xor')
            i,j=sorted(s[1] for s in operand[1:])
            require(i+1==j,'nonadjacent')
            ix.append(i)
        return '(pc '+raw(operand)+')'
    ops=',\n  '.join('.'+m+' '+' '.join(map(str,a)) for m,*a in im['ops'])
    init='r'
    constants={}
    for d,name,*_ in im['const']:
        if name=='zero' and d not in cert['zero']:
            continue
        constants[d]=name
        init='(put '+init+' '+str(d)+' '+('tab' if name=='tab' else '(fun _ => '+name+')')+')'
    carry=cert['carry']
    if not im['scan']:
        d=num(carry)
        require(carry not in constants,'carry binding')
        init='(put '+init+' '+d+' (fun l => if l == 3 then x 0 else r '+d+' l))'
    else:
        require(carry is None,'scan carry')
    lean=f"""import Pop32
open Pop32
set_option maxHeartbeats 8000000
set_option maxRecDepth 10000
set_option linter.unusedSimpArgs false
def code : List Op := [
  {ops}]
def start (x : Nat → Q) (r : RF) : RF := {init}
def done32 (x : Nat → Q) (r : RF) : RF := run x (start x r) code
variable (x : Nat → Q) (r : RF)
"""
    incoming=[]
    outgoing=[]
    covered=[]
    for d,lanes in cert['out']:
        require(any(o[:2]==['addQ',d] for o in im['ops']), 'accumulator destination')
        require(len(lanes)==4 and d not in constants and d!=carry,'accumulator binding')
        for l,t in enumerate(lanes):
            validate(t)
            outgoing.append([d,l])
            rhs=target(t,covered)
            lean+=f"""theorem lane{num(d)}_{l} : done32 x r {d} {l} = {rhs} := by
  change {raw(t)} = _
  simp only [bandMask, bytes, bytesRev, sadLeft, sadRight]
"""
    require(sorted(incoming)==sorted(outgoing),'accumulator conservation')
    require(sorted(covered)==list(range(im['k'])),'pair coverage')
    lean+=f"theorem coverage : {covered}.Perm (List.range {im['k']}) := by decide +kernel\n"
    inc=[4*d+l for d,l in incoming]
    out=[4*d+l for d,l in outgoing]
    lean+=f"theorem permutation : {inc}.Perm {out} := by decide +kernel\n"
    if carry is not None:
        lean+=f"theorem carry : done32 x r {carry} 3 = x {im['k']} := by rfl\n"
    for d,name in constants.items():
        lean+=f"theorem const{d} : done32 x r {d} = start x r {d} := by rfl\n"
    return lean

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('path',type=P)
    parser.add_argument('--symbol',default='worker')
    parser.add_argument('--start',type=lambda s:int(s,0))
    parser.add_argument('--scan',action='store_true')
    parser.add_argument('--emit',type=P)
    parser.add_argument('--replay',type=P)
    parser.add_argument('--lean',type=P)
    args=parser.parse_args()
    begin=time.perf_counter()
    im=image(args.path,args.symbol,args.scan,args.start)
    fetched=time.perf_counter()
    if args.replay:
        receipt=json.loads(args.replay.read_bytes())
        require(set(receipt)=={'image','derivation'},'receipt fields')
        require(json.dumps(im,sort_keys=True)==json.dumps(receipt['image'],sort_keys=True),'stale image')
        cert=receipt['derivation']
    else:
        cert=produce(im)
    encoded=json.dumps({'image':im,'derivation':cert},separators=(',',':'))
    generated=time.perf_counter()
    lean=render(im,cert)
    rendered=time.perf_counter()
    with tempfile.TemporaryDirectory(dir=BUILD) as tmp:
        root=P(tmp)
        src=root/'Replay.lean'
        src.write_text(lean)
        env=dict(os.environ,LEAN_PATH=tmp)
        def check(cmd):
            p=subprocess.run(cmd,env=env,cwd=HERE,capture_output=True,text=True,timeout=60)
            require(p.returncode==0 and 'warning' not in p.stdout+p.stderr,(p.stdout+p.stderr)[:1200])
        check(['lean','-o',str(root/'Pop32.olean'),'Pop32.lean'])
        built=time.perf_counter()
        check(['lean',str(src)])
    end=time.perf_counter()
    if args.lean:
        args.lean.write_text(lean)
    if args.emit:
        args.emit.write_text(encoded+'\n')
    print(json.dumps(dict(result='expression',k=im['k'],start=im['start'],end=im['stop'],
        vector_ops=len(im['ops']),cert_bytes=len(encoded)+1,proof_bytes=len(lean.encode()),
        decode=fetched-begin,generate_or_read=generated-fetched,render=rendered-generated,
        model=built-rendered,replay=end-built)))
if __name__=='__main__':
    try:
        main()
    except Exception as e:
        print(json.dumps(dict(result='unresolved',reason=str(e) or type(e).__name__)))
        sys.exit(1)
