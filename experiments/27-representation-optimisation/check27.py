"""Conservative object-level check for one leaf-function discipline."""
import collections, hashlib, json, re, subprocess
from pathlib import Path

PRESERVE = ["rbx","rbp","r12","r13","r14","r15"]
TRUSTED = {"entry":"work","cc":"sysv64","readonly":{"rdi":"u64[rsi]"},
           "writable":{"rdx":"u64[rsi]"},"returns":{"rax":"count","rdx":"sum"},
           "preserve":PRESERVE,"stack":"LIFO"}
REG = r'(?:r(?:[abcd]x|[sd]i|[sb]p|[89]|1[0-5]))'
ALIASES = {v:n for n in PRESERVE for v in
           ([n,'e'+n[1:],n[1:],n[1]+'l'] if n[1].isalpha() else [n,n+'b',n+'d',n+'w'])}
ALIASES.update({'bh':'rbx','bl':'rbx'})
# Admit instructions with at most one explicit GP destination in Intel order.
OPS = set(('mov movabs movsx movsxd movzx lea add adc sub sbb imul shr shl sar and xor or '
           'ror rol not neg inc dec popcnt tzcnt lzcnt bsf bsr shlx shrx sarx bzhi pext pdep blsr blsi '
           'blsmsk rorx btr btc bts andn bswap').split())
TEST = set('test cmp bt nop pause cld cdqe cdq cqo vzeroupper'.split())
VEC = re.compile(r'v?(?:mov(?:dqa|dqu|d|q|aps|ups|apd|upd)|p(?:add[qwd]|sub[qwd]|andn?|or|xor|test|srl[qwd]|sll[qwd]|shuf[bwd]|cmpeq[bqwd]|cmpgt[bqwd]|blendd|movmskb|broadcast[qwd]|extr[qwd]|insr[qwd]|unpck[hl]qdq)|perm(?:d|q|2i128|ps)|extracti128|inserti128|movmsk[dp]s|movmskpd|xorps|xorpd|broadcasts[sd])')
def cfg(obj):
    txt = subprocess.check_output(['objdump','-d','--no-show-raw-insn','-Mintel',str(obj)],text=True)
    body = {}
    for l in txt.splitlines():
        m=re.match(r'\s*([0-9a-f]+):\s+(\S+)\s*(.*)',l)
        if m:body[int(m[1],16)]=(m[2],m[3].strip())
    symbol=subprocess.check_output(['nm','-g','--defined-only',str(obj)],text=True)
    roots=re.findall(r'^([0-9a-f]+) T work$',symbol,re.M)
    if len(roots)!=1:return {},0
    return body,int(roots[0],16)
def check(obj,meta,token=None):
    binding=hashlib.sha256(obj.read_bytes()+meta.read_bytes()+Path(__file__).read_bytes()).hexdigest()
    def ret(result,reason):return dict(result=result,reason=reason,binding=binding)
    unknown=lambda msg:ret('unknown',msg)
    fail=lambda msg:ret('refuted',msg)
    if token and token!=binding:return unknown('stale')
    if json.loads(meta.read_text())!=TRUSTED:return fail('interface mismatch')
    # Reject multiple code sections and relocatable control flow. Use the
    # disassembly of a contiguous text section, including local labels.
    hdr=subprocess.check_output(['objdump','-h',str(obj)],text=True)
    if hdr.count(' CODE')!=1:return unknown('sections')
    rel=subprocess.check_output(['objdump','-r','-j','.text',str(obj)],text=True)
    if 'R_X86' in rel:return unknown('relocation')
    ins,start=cfg(obj)
    fall=dict(zip(ins,list(ins)[1:]))
    todo=[(start,())]
    seen={}
    ends=0
    while todo:
        pc,stack=todo.pop()
        if pc not in ins:return unknown('branch boundary or missing return')
        if pc in seen:
            if seen[pc]!=stack:return unknown('different stacks at join')
            continue
        seen[pc]=stack
        op,txt=ins[pc]
        loc=f'{pc:x} {op} {txt}'
        args=txt.split(',')
        dest=args[0].strip()
        if any(re.search(r'\b(rsp|esp|sp|spl)\b',a) for a in args):return unknown(loc)
        if op=='ret' and not txt:
            if stack:return fail('unbalanced return '+loc)
            ends+=1
            continue
        if op in ('push','pop'):
            if not re.fullmatch(REG,txt):return unknown(loc)
            if op=='push':stack=stack+(txt,)
            elif stack and stack[-1]==txt:stack=stack[:-1]
            else:return fail('non-LIFO '+loc)
        elif op.startswith('j'):
            tgt=re.fullmatch(r'([0-9a-f]+) <.+>',txt)
            if not tgt:return unknown(loc)
            todo.append((int(tgt[1],16),stack))
            if op=='jmp':continue
        elif op in TEST:pass
        elif op in OPS or op.startswith(('cmov','set')) or VEC.fullmatch(op):
            if op=='imul' and len(args)==1:return unknown(loc)
            if ALIASES.get(dest) in PRESERVE and ALIASES[dest] not in stack:
                return fail('unprotected destination '+loc)
        else:return unknown(loc)
        todo.append((fall.get(pc),stack))
    return ret('accepted',f'{len(seen)} reachable instructions, {ends} return sites') if ends else unknown('no return')
