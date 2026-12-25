"""Observed proof bodies and candidates for reviewing reuse. Do not infer mathematical equivalence from text."""
from score import *
from collections import defaultdict
# Source inventory at top-level declaration boundaries. Store prose-free hashes.
boundary=re.compile(r'^(?:@\[.*?\]\s*)?(?:(?:private|protected|noncomputable|partial) )*(theorem|lemma|def|abbrev|structure|instance|inductive|class|namespace|section|end|variable|open|example)\b[ \t]*([^\s(:{]+)?',re.M)
def inventory(src):
    src=re.sub(r'/-.*?-/|--[^\n]*','',src,flags=re.S)
    marks=list(boundary.finditer(src))
    decl={}
    for i,m in enumerate(marks):
        kind,name=m.groups()
        if not name or kind in ['namespace','section','end','variable','open','example']:continue
        text=src[m.start():marks[i+1].start() if i+1<len(marks) else len(src)]
        if name in decl:name=name+'#'+str(i)
        plain=' '.join(text.split())
        decl[name]=(kind,sha(plain),len(plain))
    return decl
def reach(g,root):
    links=defaultdict(set)
    for a,kind,b in g.get('edges',[]):
        if kind=='body':links[a].add(b)
    seen=set(); todo=[root]
    while todo:
        n=todo.pop()
        if n in seen:continue
        seen.add(n);todo.extend(links[n]-seen)
    return seen
def relevant(d,edges):
    return {name for name,(kind,h,n) in d.items() if kind in ['lemma','theorem'] and
            any(a==name or a.endswith('.'+name) for a in edges)}
def source(k,n):return readrun(k)['drafts'][n-1][1]
def bodyset(k,n):
    v=grades(k)[n-1]
    inv=inventory(source(k,n))
    used=reach(v,'answer')|reach(v,'batch_ok')|reach(v,'maskDomain')
    return inv,relevant(inv,used),used
def parentlist(k):
    r=readrun(k)
    return ([r['parent']] if r['parent'] else [])+list(r['extras'].values())
def join(seq):return ' '.join(sorted(seq))
def analysis(k,banned):
    good,_=gates(k,None,banned)
    if not good:return [],[]
    r=readrun(k)
    rows=[];origins=[]
    old={p:inventory(submitted(p)) for p in parentlist(k)}
    for n in dict.fromkeys([good[0],good[-1]]):
        inv,used,nodes=bodyset(k,n)
        same=set();edited=set()
        for p,base in old.items():
            for name,(kind,h,length) in base.items():
                if kind not in ['lemma','theorem']:continue
                fate='absent' if name not in inv else 'identical' if inv[name][1]==h else 'edited'
                if fate=='identical':same.add(name)
                if fate=='edited':edited.add(name)
                origins.append(dict(id=k,draft=n,parent=p,name=name,source=fate,used=int(name in used)))
        rows.append(dict(id=k,draft=n,first=int(n==good[0]),final=int(n==len(r['drafts'])),
                         reference_ok=int('reference_ok' in nodes),bridge=int('bridge' in nodes),
                         helpers=join(used-{'answer','batch_ok','maskDomain'}),
                         identical=join(used&same),changed=join((used&edited)-same),new_names=join(used-same-edited),
                         proof_chars=sum(inv[name][2] for name in used)))
    return rows,origins
def lineage(out):
    banned=load(D/'review.json')['excluded']
    rows=[];origins=[];forecasts=[]
    for s in stages:
        for k in sorted(labels(s)):
            a,b=analysis(k,banned)
            rows.extend(a);origins.extend(b)
            if not readrun(k)['parent']:continue
            r=readrun(k)
            first=a[0] if a else {}
            prior=grades(k)[0]
            forecasts.append(dict(id=k,forecast=' '.join(r['forecast'][0][1].split()) if r['forecast'] else '',
                inherited_compiles=int(prior.get('compiled',False)),inherited_proves=int(prior['ok']),
                **{f:first.get(f) for f in ['draft','identical','changed','new_names']}))
    table(out/'forecasts.csv',forecasts)
    table(out/'lineage.csv',rows)
    table(out/'parents.csv',origins)
if __name__=='__main__':lineage(D)
