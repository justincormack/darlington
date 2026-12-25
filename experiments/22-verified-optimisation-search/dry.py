"""Exercise both submission routes, negative controls and cumulative proof milestones."""
from tempfile import TemporaryDirectory
from tickets import *


def dry():
    rows=[]
    for t,a in [('compact','C'),('fifo','B'),('match','I')]:
        with TemporaryDirectory(dir=WORK) as tmp:
            d=Path(tmp)
            _,cfg=packet(d,dict(task=t,arm=a,limit=300))
            (d/'ticket.json').write_text(json.dumps(dict(cfg,origin=time.monotonic())))
            def test(src, label, success, route='single'):
                (d/'Solution.lean').write_text(src)
                p,_=run(d,['python3','submit.py',label,route],False)
                print(t,label,p.stdout[:220],flush=True)
                assert (p.returncode==0)==success
                row=json.loads((d/'attempts.jsonl').read_text().splitlines()[-1])
                rows.append(dict(task=t,label=label,ok=row['ok'],elapsed=row['end']-row['start']))
            if t=='match':
                test('import Fixed\ntheorem p1 : Goal f1 := by sorry','1',False)
                body='import Fixed\n'
                for i,k in enumerate(FIXED,1):
                    src=dict(family())[k].split('import Spec')[1]
                    body+=f'namespace T{i}\n'+src+f'end T{i}\ntheorem p{i} : Goal f{i} := T{i}.answer\n'
                    test(body,str(i),True)
            if t=='compact':
                (d/'family.txt').write_text('gather-full')
                test(dict(family())['gather-full'],'one',True,'family')
                test((d/'Start.lean').read_text(),'unproved',False,'family')
            if t=='fifo':
                test((d/'Start.lean').read_text(),'test',True)
                test('import Spec\ndef target : QueueFn := fun _ _ => ([],[])','bad',False)
                test(baseline(t),'proof',True)
    save('dry.json',rows)


if __name__=='__main__':
    dry()
