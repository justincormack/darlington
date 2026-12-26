"""Offline integrity checks over archived evidence. No generated code execution."""
from analyse27 import *
from classify27 import classify,activity
from questions27 import groups
from session import records

def audit():
    m=read(DATA/'manifest.json')
    assert json.loads(json.dumps(waves()))==m['jobs']
    for file,h in m['hashes'].items():assert sha((ROOT.parent/file).read_bytes())==h,file
    identities=set()
    counts=Counter()
    for j in jobs():
        k=key(*j)
        t,a,v,b,cpu=j
        r=result(k)
        assert r['thread'] and r['thread'] not in identities
        identities.add(r['thread'])
        assert r['prompt']==message(*j) and sha(r['prompt'].encode())==m['prompts'][k]
        assert r['cpu']==cpu and r['limit']==LIMIT and r['elapsed']<LIMIT+1 and r['job']==list(j)
        assert r['changed'] in ([],['kernel.'+EXT[a]]) and not r.get('truncated')
        replay=replay_data()[k]
        n=nominations()[k]
        assert sha(r['starter'].encode())==replay[0]['source']
        if v!='R':
            base=placement(reference(t,a),0)
            assert base['bin']==replay[0]['bin']
            assert n['baseline']==gm(times(r['baseline']))
        for i,(x,c,g) in enumerate(zip(r['attempts'],n['attempts'],replay[1:],strict=True)):
            assert sha(x['src'].encode())==g['source']
            assert g.get('obj')==x.get('obj') and g.get('bin')==x.get('bin')
            assert c['family']==classify(k,i,x,r['starter']) and c['activity']==activity(c['family'])
            if 'check' in g:
                assert c['check']==g['check']['result']
                if a=='T':assert g['check']==x['check']
            if 'score' in x:assert x['score']==gm(times(x['rows']))
            counts.update({'attempts':1,'builds':int('obj' in x),'scores':int('score' in x)})
        for tag,i in n['picks'].items():
            limit=int(tag[-2:])
            eligible=[z for z,(x,c) in enumerate(zip(r['attempts'],n['attempts']))
                      if x['elapsed']<=limit and 'score' in x and activity(c['family'],tag.startswith('narrow'))==v
                      and (tag.startswith('empirical') or a!='T' or c['check']=='accepted')
                      and (not tag.startswith('enforce') or a!='S' or c['check']=='accepted')]
            pool=[(r['attempts'][z]['score'],z) for z in eligible]
            if v!='R':pool.append((n['baseline'],-1))
            assert i==(min(pool)[1] if pool else None)
            if i!=None and i>=0:assert reserve_data()[resolve(k,i)]['bin']==replay[i+1]['bin']
    for t,a,c in itertools.chain(*groups()):
        r=result(t+'-Q'+a)
        assert r['thread'] not in identities and not r['changed']
        identities.add(r['thread'])
    for id,r in reserve_data().items():
        if 'failure' in r:continue
        assert placement(id,0)['bin']==r['bin']
        assert placement(id,0)['entry']!=placement(id,32)['entry']
        if r['repair']:continue
        for p in PADS:
            samples=placement(id,p)['samples']
            assert [s['seed'] for s in samples]==list(SEEDS)
            assert all(len(s['rows'])==4*ROUNDS for s in samples)
    from tables27 import holds
    for z in records(DATA/'tables.csv'):
        if z['table']:
            assert z['bin']==placement(z['id'],z['pad'])['bin']
            assert holds(bytes.fromhex(z['table']),int(z['width']))
    print(len(identities),'fresh sessions,',dict(counts),len(reserve_data()),'holdout entries')
if __name__=='__main__':audit()
