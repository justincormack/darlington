"""Freeze query families and disjoint Rust subtrees before any application profiles."""
from common12 import *
from collections import defaultdict

GROUPS=['train','shift_train','dev','first','shift','revision']
NAMES=['literal','regex','output']
WEIGHTS={'primary':[12,5,3],'shift':[3,5,12]}
QUERIES={
 'train':['VecDeque','pub (struct|enum) ','let '],
 'shift_train':['BTreeSet','(impl|trait) [A-Z]','fn '],
 'dev':['HashSet','(pub|unsafe) fn ','use '],
 'first':['BTreeMap','(fn|struct) [a-zA-Z_]+','::'],
 'shift':['HashMap','(let|const) [a-zA-Z_]+','self'],
 'revision':['Box::new','(enum|struct|trait) [A-Z]',' = '],
}


def queries(group):
    a,b,c=QUERIES[group]
    return [('-F',a),('-F','DarlingtonAbsent'+group),('-c',b),('-F',c)]


def category(i):
    return [0,0,1,2][i]


def args(exe,group,i):
    return [str(exe),'--no-config','--threads','1','--color','never','--no-heading',
            '--block-buffered','-H','-n',*queries(group)[i],'src']


def training(mix):
    group='train' if mix=='primary' else 'shift_train'
    a,b,c=WEIGHTS[mix]
    return [(group,i) for i,n in enumerate([a,a,2*b,2*c]) for _ in range(n)]


def corpus():
    tree=WORK/'tree'
    # Take whole leaf directories of regular Rust files. Exclude every
    # duplicate content after the first occurrence, including empty files.
    groups=defaultdict(list)
    seen=set()
    for root in ('compiler','library','src'):
        for base,dirs,files in os.walk(tree/root):
            dirs.sort()
            if dirs: continue
            for f in sorted(files):
                p=Path(base)/f
                if p.suffix!='.rs' or not p.is_file() or p.is_symlink(): continue
                h=sha(p)
                if h in seen or p.stat().st_size==0: continue
                groups[p.parent].append((p,p.stat().st_size,h))
                seen.add(h)
    total=sum(p[1] for g in groups.values() for p in g)
    count=sum(len(g) for g in groups.values())
    bins={g:[] for g in GROUPS}
    sizes={g:0 for g in GROUPS}
    for ps in sorted(groups.values(),key=lambda x:-sum(p[1] for p in x)):
        size=sum(p[1] for p in ps)
        dest=min(GROUPS,key=lambda g:(2*sizes[g]+size)*size/total**2 + (2*len(bins[g])+len(ps))*len(ps)/count**2)
        bins[dest].extend(ps)
        sizes[dest]+=sum(p[1] for p in ps)
    rows=[]
    index={}
    for g,ps in bins.items():
        d=WORK/g/'src'
        reset(d)
        for p,n,h in sorted(ps):
            rel=p.relative_to(tree)
            out=d/rel
            out.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(p,out)
            out.chmod(0o444)
            rows.append([g,rel,n,h])
        index[g]=dict(files=len(ps),bytes=sizes[g],queries=queries(g))
    assert len({r[3] for r in rows})==len(rows)
    save('corpus','group path bytes sha',rows)
    record('corpus',dict(archive=sha(WORK/'corpus.tar.gz'),groups=index,weights=WEIGHTS))
    print([(k,v['files'],v['bytes']) for k,v in index.items()])


if __name__=='__main__':
    corpus()
