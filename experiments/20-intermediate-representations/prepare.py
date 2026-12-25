"""Build catalogues, audit common automation, test the grader and freeze assignments."""
from grade import *
def statements(t):
    src=(E/t/'Proofs.lean').read_text()
    return re.findall(r'^theorem .*?(?= := by)',src,re.M|re.S)
def probe(d,imports,claim,unfold):
    (d/'Probe.lean').write_text(f'import {imports}\n{claim} := by\n  intros\n  try simp [{unfold}]\n  all_goals grind\n')
    r=lean(d,'Probe.lean')
    return dict(claim=claim,unfold=unfold,ok=r.returncode==0,log=r.stdout)
def prepare(t):
    claims=statements(t)
    assert claims and all(':= by' not in x for x in claims)
    (E/t/'Claims.txt').write_text('\n\n'.join(claims)+'\n')
    record={}
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        record['setup_s']=packet(d,t,'D')
        initial=hashes(d)
        control=(E/t/'Control.lean').read_text()
        cases={'control':control,'gap':'import Task\ntheorem answer : Goal := by sorry',
               'axiom':'import Task\naxiom substitute : Goal\ntheorem answer : Goal := substitute',
               'weaker':'import Task\ntheorem answer : Goal → Goal := id'}
        for label,body in cases.items():
            with tempfile.TemporaryDirectory() as w:
                z=Path(w)
                shutil.copytree(d,z,dirs_exist_ok=True)
                g=check(z,body,'D',initial)
                assert g['ok']==(label=='control'),g.get('log')
                g.pop('edges',None)
                record[label]=g
        with tempfile.TemporaryDirectory() as w:
            z=Path(w)
            shutil.copytree(d,z,dirs_exist_ok=True)
            (z/'Task.lean').write_text('def Goal := True\n')
            g=check(z,'import Task\ntheorem answer : Goal := trivial','D',initial)
            assert g['reason']=='changed packet'
            record['altered']=g
        names=re.findall(r'^def (\w+)',(E/t/'Steps.lean').read_text(),re.M)
        record['steps']=[probe(d,'Steps',s.replace('theorem ','example ',1).replace(s.split()[1],'',1),', '.join(names)) for s in claims]
        record['goal']=probe(d,'Task','example : Goal','Goal, target')
        assert not record['goal']['ok']
    return record
def schedule():
    rng=random.Random(202041)
    blocks=[]
    for block in range(4):
        jobs=[dict(task=t,arm=a,budget=120,block=block+1) for t in tasks for a in 'ABCD']
        rng.shuffle(jobs)
        for i,j in enumerate(jobs,1):j['id']=f's{block*12+i:02}'
        blocks.append(jobs)
    return blocks
def freeze():
    packets={}
    for t in tasks:
        for arm in 'ABCD':
            with tempfile.TemporaryDirectory() as tmp:
                d=Path(tmp)
                packet(d,t,arm)
                m=hashes(d)
                if arm!='A':
                    last=packets[t+chr(ord(arm)-1)]
                    assert last.items()<=m.items()
                    assert m.keys()-last.keys()==dict(B={'Steps.lean','Steps.olean'},C={'Claims.txt'},D={'Proofs.lean','Proofs.olean'})[arm]
                packets[t+arm]=m
    return dict(blocks=schedule(),packets=packets,seed=202041,parallel=6,
                files={s:digest((E/s).read_bytes()) for s in ('grade.py','dispatch.py','Check.lean','prompt.txt','common.py','prepare.py','protocol.md')})
if __name__=='__main__':
    if 'probe' in sys.argv:
        for t in tasks:save(D/(t+'-checks.json'),prepare(t))
    if 'freeze' in sys.argv:save(D/'freeze.json',freeze())
