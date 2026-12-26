"""Replay allocation metadata from scored bitcode using the 28.5 reader."""
from cohorts import *
sys.path.insert(0,str(ROOT.parent/'28-compiler-decomposition/backend'))
import machine as mach
def trace():
    rows=[]
    for n in names:
        for m in ['M3','R3','F3','R0','M0','F0','Rb']:
            k=n+('alloc' if m=='Rb' else 'base')+m
            d=BUILD/k
            args=llc+(['-O0'] if m[-1]=='0' else ['-O3'])+(['-regalloc=basic'] if m=='Rb' else [])
            log=[]
            record=dict(key=k,bc=hashfile(d/'post.bc'),log=log)
            for tag in ['before=greedy','after=prolog-epilog']:
                if tag=='before=greedy' and m[-1]!='3':continue
                try:
                    text=run(d,log,tag,args+['-stop-'+tag,'post.bc','-o','-'])
                    record[tag]=dict(digest=cli.sha(text),functions=mach.metrics(text))
                except Exception as e:record[tag]=dict(error=str(e))
            rows.append(record)
    return rows
def report(rows):
    out=[]
    for row in rows:
        def total(field,at='after=prolog-epilog'):
            if 'functions' not in row.get(at,{}):return ''
            vals=[v[field] for v in row[at]['functions']]
            return max(vals) if field=='frame' else sum(vals)
        out.append(dict(key=row['key'],virtuals=total('referenced','before=greedy'),
                        peak_frame=total('frame'),slots=total('spillSlots'),loads=total('loads'),
                        stores=total('stores'),machine_ops=total('n')))
    cli.table(D/'frames.csv',out)
if __name__=='__main__':
    if 'collect' in sys.argv:cli.write(D/'frames.json.gz',trace())
    report(cli.read(D/'frames.json.gz'))
