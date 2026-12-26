"""Review public implementation structure before opening timings."""
from launch27 import *

def jobs():
    for wave in waves():
        yield from wave
def result(k):return read(DATA/(k+'.json.gz'))
def review_rows(w):
    for j in waves()[w]:
        k=key(*j)
        r=result(k)
        for i,a in enumerate(r['attempts']):
            if a.get('valid'):
                yield k,i,a['src']
def txt(w):
    seen={}
    for k,i,s in review_rows(w):
        if s in seen:
            print(k,i,'same as',seen[s])
            continue
        seen[s]=k+':'+str(i)
        print(k,i,len(s))
        prev=next((t for t in reversed(list(seen)) if seen[t].split(':')[0]==k and t!=s),None)
        if prev:
            import difflib
            change=list(difflib.unified_diff(prev.splitlines(),s.splitlines(),n=0))
            print('\n'.join(t[:180] for t in change if t.startswith('+') and not t.startswith('+++'))[:650])
        else:
            print(' '.join(t.strip() for t in s.splitlines() if t.strip())[:1000])
if __name__=='__main__':
    for w in sys.argv[1:]:txt(int(w))
def summary(n):
    for j in waves()[n]:
        k=key(*j)
        r=result(k)
        print(k,len(r['attempts']))
        prev=None
        for i,a in enumerate(r['attempts']):
            if not a.get('valid'):continue
            s=a['src'].lower()
            pats={'start':'__never__','mask':'movmsk|movemask|permd|permutevar|cttz|tzcnt|trailing_zero|popcnt|ctpop|pext',
                  'table':r'table|lut|perm|\.long|\[16 x|\[u32;|blend|\.quad','vector':'ymm|xmm|<\\d+ x|_mm|simd',
                  'group':'mask|group|batch|chunk|block|sample|classif|sparse|dense|[a-z]mix|fraction|choose',
                  'index':'prefix|index|rank|accum|scratch[^:]|r9[^d]|r9d','new':'fast|class|sample|prob|adapt|rate|density|dispatch',
                  'calls':'\\bcall\\b|extern|fn |define '}
            if r['starter']==a['src']: sig='starter'
            else:sig=' '.join(f'{z}{len(re.findall(pattern,s))}' for z,pattern in pats.items() if re.search(pattern,s))
            if sig!=prev:print(i,len(s),sig)
            prev=sig
