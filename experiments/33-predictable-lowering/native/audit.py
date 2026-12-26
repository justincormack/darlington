"""Check archived measurements, including votes, placement and matched inputs."""
import csv
import hashlib
import subprocess as sp
import gzip
import json
import sys
from pathlib import Path
from statistics import median
from run import HERE, SEEDS, ROUNDS, CLASSES, PADS, sha, write_csv


def main(dest):
    with gzip.open(dest/'raw.json.gz','rt') as f:
        data=json.load(f)
    source={name:sha(HERE/name) for name in data['sources']}
    if source['run.py']!=data['sources']['run.py']:
        prior=sp.check_output(['patch','-R','-s','-o','-','run.py'],cwd=HERE,
                              input=(HERE/'parallel.patch').read_bytes())
        source['run.py']=hashlib.sha256(prior).hexdigest()
    assert data['sources']==source
    assert data['seeds']==SEEDS and data['rounds']==ROUNDS
    results = {r['key']:r for r in csv.DictReader((dest/'results.csv').open())}
    assert list(results)==[r['key'] for r in data['manifest']]
    costs=[]
    samples=[]
    for task,group in data['tasks'].items():
        keys=[k for k,row in results.items() if row['task']==task and row['checked']=='1']
        assert len(group['timing'])==len(SEEDS)*len(PADS)
        totals={k:0 for k in keys}
        positions={}
        seen={}
        ratios={}
        rejected=0
        raw_rounds=0
        for b in group['timing']:
            pad=b['pad']
            seed=b['seed']
            assert b['keys']==keys and set(b['classes'])==set(CLASSES[task])
            for k,a in b['address'].items():
                pos=int(a,16)%4096
                assert pos==int(group['tests'][k][str(pad)]['symbols'].split()[0],16)%4096
                assert pos==positions.setdefault((k,pad),pos)
            for cls,block in b['classes'].items():
                workload=block['calls'],block['m'],block['lengths']
                assert workload==seen.setdefault((seed,cls),workload)
                kept=[]
                raw_rounds+=len(block['rows'])
                for row in block['rows']:
                    assert sorted(row['order'])==list(range(len(keys)))
                    pair={keys[i]:n for i,n in zip(row['order'],row['ns'],strict=True)}
                    for k,v in pair.items():
                        totals[k]+=v
                    if row['sibling_ticks']:
                        rejected+=1
                        continue
                    if len(kept)%2:
                        assert list(kept[-1])==list(reversed(pair))
                    kept.append(pair)
                assert len(kept)<=ROUNDS
                if len(kept)==ROUNDS:
                    for k in keys:
                        ratio=median(r[k]/r[group['ref']] for r in kept)
                        assert (k,pad,cls,seed) not in ratios
                        ratios[k,pad,cls,seed]=ratio
        print(task,len(keys),'admitted',raw_rounds,'rounds',rejected,'busy')
        for k,tests in group['tests'].items():
            assert (k in keys)==all(x['status']==0 for x in tests.values())
            costs.append(dict(key=k,task=task,check_s=sum(x.get('seconds',0) for x in tests.values()),
                         check_cpu_s=sum(x.get('cpu',0) for x in tests.values()),
                         calls=sum(x.get('calls',0) for x in tests.values()),
                         depth=max(x.get('stack_changed_bytes',0) for x in tests.values()),
                         batch_s=totals.get(k,0)/1e9))
        for k in keys:
            shifted=(positions[k,32]-positions[k,0])%64==32
            assert shifted==bool(int(results[k]['shifted']))
            passes=True
            worst=0
            for pad in PADS:
                for cls in CLASSES[task]:
                    rs=[ratios[k,pad,cls,s] for s in SEEDS if (k,pad,cls,s) in ratios]
                    if len(rs)<4 or sorted(rs)[3]>1.05:
                        passes=False
                    if rs:
                        worst=max(worst,median(rs))
            assert (passes and shifted)==bool(int(results[k]['qualified']))
            assert float(results[k]['worst'] or 0)==worst
            if k!=group['ref'] and all(group['tests'][k][p]['sha256']==group['tests'][group['ref']][p]['sha256']
                              for p in ('0','32')):
                samples.append(results[k])
        blocks=group['timing']
        print(task,'s',sum(b['seconds'] for b in blocks),'cpu',sum(b['cpu'] for b in blocks),
              'launch',sum(b['launch'] for b in blocks))
    write_csv(dest/'costs.csv',costs)
    if samples:
        write_csv(dest/'identical.csv',samples)
    print('wall',data['end']-data['start'],'cpu',data['children_cpu'],'driver',data['parent_cpu'],
          'peak child',data['child_peak_kib'],'peak parent',data['parent_peak_kib'])
    print('test wall',sum(r['check_s'] for r in costs),'cpu',sum(r['check_cpu_s'] for r in costs))
    print('identical to baseline',len(samples),'qualified',sum(int(r['qualified']) for r in samples))

if __name__=='__main__':
    main(Path(sys.argv[1]))
