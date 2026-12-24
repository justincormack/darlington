"""Cross independent builds and independent file copies, without changing the choices."""
from timed import *
import itertools,resource

def compare(other,tag):
    roots={'first':W,'repeat':other}
    evidence={}
    rng=random.Random(16121)
    for label,root in roots.items():
        for k,meta in load(D/'inputs.json').items():
            checks={p.name:sha(p) for p in (root/k/'src').iterdir()}
            assert digest(json.dumps(checks,sort_keys=True).encode())==meta['hash']
        for a in 'RM':
            exe=root/'bin'/('15-'+a)
            raw=sp.check_output(['objcopy','-O','binary','-j','.text',exe,'/dev/stdout'])
            evidence[label+a]=[sha(exe),digest(raw)]
    cells=[]
    for key in ['hold2/large','train/large','hold1/large','hold1/small']:
        jobs=list(itertools.product(roots,roots,MODES))
        rolls=[]
        for j in range(16):
            events=[]
            t=sibling()
            for b,f,m in rng.sample(jobs,len(jobs)):
                a,flag=MODES[m]
                exe=roots[b]/'bin'/('15-'+a)
                before=resource.getrusage(resource.RUSAGE_CHILDREN)
                ns=search(exe,flag,roots[f]/key)
                after=resource.getrusage(resource.RUSAGE_CHILDREN)
                events.append([b,f,m,ns,after.ru_minflt-before.ru_minflt,after.ru_majflt-before.ru_majflt])
            rolls.append(dict(events=events,sibling=[x-y for x,y in zip(sibling(),t)]))
        cells.append(dict(key=key,rounds=rolls))
    dump(D/(tag+'.json'),dict(executables=evidence,cells=cells))
def summarize(tag):
    data=load(D/(tag+'.json'))
    rows=[]
    for cell in data['cells']:
        for b,f in itertools.product(['first','repeat'],repeat=2):
            series=[{m:v for x,y,m,*v in r['events'] if (x,y)==(b,f)} for r in cell['rounds'][1:]]
            assert len(series)==15 and all(set(rd)==set(MODES) for rd in series)
            rows.append([cell['key'],b,f,*[st.median(rd[m][0] for rd in series)/1e6 for m in MODES],
                         *[st.median(rd[m][0]/rd['R'][0] for rd in series) for m in 'MF'],
                         *[st.median(rd[m][1] for rd in series) for m in MODES],
                         sum(rd[m][2] for m in MODES for rd in series)])
    return rows
if __name__=='__main__':
    from account import table
    compare(Path(sys.argv[1]),'cross')
    table(D,'cross','key build files R_ms M_ms F_ms M_R F_R R_minor M_minor F_minor major',summarize('cross'))
