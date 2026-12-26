"""Post-study diagnostic on the recorded linked graph. Never grants trial credit."""
from analyse27 import *

# This small subset has no implicit writes to protected registers and no calls.
# Permit no protected or stack register operand, even as an input.
OPS=set("""add dec je jne mov ret xor vextracti128 vmovdqu vmovq vpaddq vpxor
 vzeroupper nop vpsrldq test vpsllq and jb cmp vpand sub jae lea inc
 vpcmpgtq shr adc popcnt vmovmskpd vpermd vblendvpd bt vpmovzxbd cmovae
 vpsrlq vpcmpeqd cmove vpor vptest jmp neg vpcmpeqq shl vmovdqa vpsubq
 jbe or setb sete vpshufd""".split())
SPECIAL={'data16 cs nop WORD PTR [rax+rax*1+0x0]','xchg ax,ax'}
PROTECTED=re.compile(r'\b(?:(?:r|e)?(?:bx|bp|sp)|bl|bh|bpl|spl|r1[2-5][dwb]?)\b')
def leaf(g):
    if g['external']:return 'external or indirect control'
    ends=0
    for l in g['linked'].splitlines():
        text=l.split(': ',1)[1].split(' #')[0]
        if text in SPECIAL:continue
        op=text.split()[0]
        if PROTECTED.search(text):return 'protected or stack operand'
        if op not in OPS:return 'unsupported '+op
        if op=='ret':
            if text!='ret':return 'return adjustment'
            ends+=1
    return 'leaf' if ends else 'no return'

def diagnostic():
    start=time.time()
    rows=[]
    for j in jobs():
        k=key(*j)
        if j[1] not in 'ST':continue
        for i,r in enumerate(replay_data()[k],-1):
            if 'check' not in r:continue
            status=leaf(r)
            if i==-1:
                if j[2]=='R':assert status=='protected or stack operand'
                else:assert status=='leaf'
            rows.append(dict(k=k,i=i,obj=r['obj'],bin=r['bin'],prior=r['check']['result'],diagnostic=status))
    for ins in ['mov r15w,ax','xor r12d,r12d','setb bl','mov bh,1','add bpl,3',
                'mov rsp,rax','data16 xor eax,eax','pushfq','ret 8','call 42']:
        assert leaf(dict(external=[],linked='1: '+ins+'\n2: ret'))!='leaf'
    table(DATA/'leaf.csv',rows)
    print(len(rows),'replays',round(time.time()-start,3),'s')
    print(Counter((r['prior'],r['diagnostic']) for r in rows if r['i']>=0 and 'R' not in r['k']))
if __name__=='__main__':diagnostic()
