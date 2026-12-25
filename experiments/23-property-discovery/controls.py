"""Dry run against bad contracts and two adverse, otherwise correct resource fixtures."""
from launch import *
from mechanism import cases

def check():
    logs={}
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        packet(d,dict(task='compact',arm='F2',limit=135))
        (d/'origin').write_text(str(time.monotonic()))
        base=source('compact')
        fixtures=dict(base=base,gap=base.split('theorem')[0]+'theorem answer : Goal target := by sorry',
                      weak=base.split('theorem')[0]+'theorem answer : True := trivial',
                      wrong=base.split('theorem')[0].replace('xs.filter','xs.pop.filter'),
                      early=cases()['eager'],late=cases()['late'],
                      pairs=read(PREV/'data/trials/2Acompact.json.gz')['attempts'][5]['src'])
        for k,s in fixtures.items():
            (d/'Solution.lean').write_text(s)
            p=subprocess.run(['python3','submit.py',k],cwd=d,capture_output=True,text=True,timeout=60,
                             env=dict(os.environ,ELAN_TOOLCHAIN=TOOL))
            a=json.loads((d/'attempts.jsonl').read_text().splitlines()[-1])
            print(k,a['ok'],a.get('blocked'),a.get('flags'),a.get('error','')[:65],flush=True)
            assert a['ok']==(k in ['base','early','late','pairs'])
            if a['ok']:assert a['blocked']==(k in ['early','pairs'])
            logs[k]=a
    write(DATA/'controls.json.gz',logs)

if __name__=='__main__':check()
