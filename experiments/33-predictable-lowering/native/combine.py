"""Deduplicate fixed reference rows and pair R3 edits to edited full Rust."""
import csv
import gzip
import json
from pathlib import Path
from statistics import median
import sys
from run import HERE, SEEDS, ROUNDS, write_csv


def edited(data):
    pairs={}
    for task,group in data['tasks'].items():
        for b in group['timing']:
            keys=b['keys']
            for cls,info in b['classes'].items():
                kept=[dict(zip(r['order'],r['ns'],strict=True))
                      for r in info['rows'] if not r['sibling_ticks']]
                assert len(kept)==ROUNDS
                for i,k in enumerate(keys):
                    if k.endswith('R3'):
                        h=task+'H'+k[2:-2]+'Rust'
                        j=keys.index(h)
                        rs=pairs.setdefault((k,h,b['pad'],cls),{})
                        rs[b['seed']]=median(r[i]/r[j] for r in kept)
    rows=[]
    for (k,h,pad,cls),ratios in pairs.items():
        assert sorted(ratios)==SEEDS
        rows.append(dict(key=k,edited=h,pad=pad,workload=cls,median=median(ratios.values()),
                         within=sum(r<=1.05 for r in ratios.values()),**{f's{s}':ratios[s] for s in SEEDS}))
    return rows


def combine(root,out):
    unique={}
    refs={}
    for group in ('primary','derivatives','maintenance'):
        folder=root/group
        with gzip.open(folder/'raw.json.gz','rt') as f:
            data=json.load(f)
        for entry in data['tasks'].values():
            k=entry['ref']
            hashes={p:d['sha256'] for p,d in entry['tests'][k].items()}
            assert hashes==refs.setdefault(k,hashes)
        for row in csv.DictReader((folder/'results.csv').open()):
            k=row['key']
            if k in unique:
                assert k==row['ref'] and unique[k]['qualified']==row['qualified']=='1'
            else:
                unique[k]=dict(**row,cohort=group)
        if group=='derivatives':
            write_csv(out/'edited.csv',edited(data))
    write_csv(out/'results.csv',list(unique.values()))

if __name__=='__main__':
    combine(HERE,Path(sys.argv[1]) if len(sys.argv)>1 else HERE)
