"""Exact expression certificates and scale probes on actual linked input."""
from kit import *
import resource,random
sys.path.append(str(R.parent/'31-producer-evidence'))
import build
build.W=W/'scale'
def scale(n):
    source=""".intel_syntax noprefix
.text
.globl worker
.type worker,@function
worker:
vpbroadcastd ymm2,[rip+mask]
vbroadcasti128 ymm3,[rip+tab]
vpxor xmm1,xmm1,xmm1
L:
"""
    for j in range(n):
        source+=f"""vmovdqu ymm8,[rdi+{8+32*j}]
vpblendd ymm9,ymm8,ymm0,192
vpermq ymm9,ymm9,147
vpxor ymm9,ymm9,ymm8
vpblendd ymm0,ymm8,ymm8,192
vpand ymm10,ymm9,ymm2
vpshufb ymm10,ymm3,ymm10
vpsrlw ymm9,ymm9,4
vpand ymm9,ymm9,ymm2
vpshufb ymm9,ymm3,ymm9
vpaddb ymm9,ymm9,ymm10
vpsadbw ymm9,ymm9,ymm1
vpaddq ymm4,ymm4,ymm9
"""
    source+=f"""add rdi,{32*n}
sub rsi,{4*n}
jne L
ret
.size worker,.-worker
.section .rodata
mask: .long 0x0f0f0f0f
tab: .byte 0,1,1,2,1,2,2,3,1,2,2,3,2,3,3,4
"""
    f=W/f'scale{n}.S'
    f.write_text(source)
    return build.build(str(n),f)
def kernel(k,f,p,scan=False,start=None,replay=False):
    dst=W/(k+str(p)+'.cert')
    extra=['--start',str(start)] if start!=None else []
    if scan:extra+=['--scan','--symbol','work']
    cmd=['python3',str(R/'kernel/check.py'),str(f),*extra,'--replay' if replay else '--emit',str(dst)]
    begin=time.perf_counter()
    try:
        proc=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=R.parents[1])
        _,status,usage=os.wait4(proc.pid,0)
        proc.returncode=os.waitstatus_to_exitcode(status)
        out,err=proc.communicate()
        r=json.loads(out)
        r.update(rss=usage.ru_maxrss,cpu=usage.ru_stime+usage.ru_utime)
        if r['result']=='expression':r['certificate']=json.loads(dst.read_text())
    except Exception as e:r=dict(result='error',reason=str(e))
    r.update(wall=time.perf_counter()-begin,key=k,pad=p,sha=sha(f.read_bytes()))
    return r
def batch(key):
    if key=='scale':
        for n in [1,2,4,8]:scale(n)
        order=[1,2,4,8]*3
        random.Random(3200).shuffle(order)
        return [kernel('u'+str(n),build.W/str(n)/'0.so',0) for n in order]
    if key=='faults':
        return [kernel('!'+r['key'],path('!'+r['key']),0,start=96) for r in cli.read(R/'faults/manifest.json')]
    reg=cli.read(D/'regions.json')
    return [kernel(k,path(k,p),p,k.startswith('Q'),reg[k][0]) for k in cli.read(D/'stages.json')[key] for p in (0,32)]
if __name__=='__main__':
    for key in sys.argv[1:]:
        out=batch(key)
        cli.write(D/f'lean-{key}.json.gz',out)
        for v in out:print(v['key'],v['result'],str(v.get('reason',v.get('replay')))[:100],flush=True)

def extra():
    keys={q['key']:int(q['header_hex'],16) for q in cli.records(R/'corpus/regions.csv')}
    return [kernel(k,path(k,p),p,k.startswith('Q'),keys[k])
            for k in ['P1v','P3v','P5v','Q1v'] for p in (0,32)]
