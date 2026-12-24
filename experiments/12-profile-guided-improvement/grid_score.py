from grid12 import *
from score12 import score,FACTOR,defaultdict

ARMS=list('ABCDXEGH')+['Ar','Ab','Br','Bb']


def analyse(tag):
    times=defaultdict(list)
    classes={}
    costs=defaultdict(list)
    for row in read(tag):
        k=tuple(int(row[f]) if f in ('width','stride','q','left') else row[f] for f in KEY.split())
        name='-'.join(map(str,k))
        classes[name]=i=category(k)
        a=row['arm']
        n=int(row['reps'])
        assert int(row['digest'])==payload(k)[1]*n%(1<<64)
        values=times[a,name]
        assert len(values)==int(row['round'])
        values.append(int(row['total'])/n)
        if len(values)>5:
            costs[a,i].append([int(row[f])/n for f in bench.SCOPES])
    save(tag+'-phases','arm class '+' '.join(bench.SCOPES),
         ([*k,*[round(mean(s)) for s in zip(*v)]] for k,v in sorted(costs.items())))
    pairs=['BA','XB'] if tag=='pilot' else FACTOR+['XB','HA','EA','GA','CG','CE']
    if tag=='grid':
        pairs+=[('Ar','A'),('Ab','Ar'),('Br','B'),('Bb','Br')]
        assert len(classes)==36
    score(tag,times,classes,MIX,pairs)


def inspect(labels):
    rows=[]
    prof=[]
    for a in labels:
        d=folder(a)
        rec=load('grid-'+a)
        assert sha(d/'grid')==rec['binary']
        if 'inspection' in rec:
            assert rec['binary']==rec['inspection']['binary']
            if a!='H':
                records=[r for f in (TEN/'data').glob('*-build.csv') for r in csv.DictReader(f.open())]
                assert any(r.get('source')==rec['source'] for r in records),a
        weights='-'
        if (d/'app.ll').exists():
            for m in (d/'app.ll').read_text().split('; ModuleID'):
                body=re.search(
                    r'^define [^\n]*Borrowed[^\n]*5apply\(.*?^}',m,re.M|re.S)
                if body:
                    br=re.search('  br i1 .*',body[0])[0]
                    if '!prof ' in br:
                        weights=re.search('^'+br.split('!prof ')[1].split(',')[0]+r' = (.*)',m,re.M)[1]
        for name,asm in signs.functions(d).items():
            part=signs.part(name)
            if part not in ['apply','rect','scan','once']: continue
            addr=int(asm.split(':')[0],16)
            jump=re.search(r'\s(j\w+)\s+',asm)
            rows.append([a,part,hex(addr),len(asm.splitlines()),asm.count('paddq'),asm.count('call'),
                         jump[1] if jump else '-',weights if part=='apply' else '-'])
        if a in PROF:
            counts=(d/'counts').read_text()
            for fn,blocks in re.findall(r'^  (\S+):\n    Hash: .*\n    Counters: .*\n    Block counts: \[(.*)\]',counts,re.M):
                if any(s in fn for s in ('5apply','4scan','4once','10rectangles','6retain','4main','11apply_words')):
                    prof.append([a,fn,blocks])
    save('signals','arm part entry lines paddq calls first_jump first_branch_weights',rows)
    save('profile-counts','arm symbol counters',prof)


if __name__=='__main__':
    if sys.argv[1]=='dev':
        inspect(list('ABCDXEGH'))
        analyse('pilot')
        analyse('development')
    elif sys.argv[1]=='freeze':
        record('grid-freeze',{a:sha(DATA/('grid-'+a+'.json')) for a in ARMS})
    else:
        if '--analyse' not in sys.argv:
            assert load('grid-freeze')=={a:sha(DATA/('grid-'+a+'.json')) for a in ARMS}
            inspect(list('ABCDXEGH'))
            sample('grid',ARMS.copy(),list(cases(FRESH)))
        analyse('grid')
