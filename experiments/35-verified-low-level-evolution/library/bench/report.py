"""Summarise one reserve record. Every ratio uses the same block, regime and shift."""
import argparse
import csv
import json
from pathlib import Path
from statistics import median


def stats(values):
    mid = median(values)
    mad = median(abs(x-mid) for x in values)
    return f'{mid:.3f} ± {mad:.3f}'


def report(name, reference):
    info = json.loads(Path(name+'.json').read_text())
    with open(name+'.csv') as f:
        rows = list(csv.DictReader(f))
    all_ids = [str(i) for i in range(len(info['builds']))] + ['control']
    t = {(r['id'], r['regime'], int(r['shift']), int(r['block'])):int(r['full_ns'])
         for r in rows}
    if len(t) != len(rows) or len(rows) != 36*len(all_ids):
        raise ValueError('incomplete or duplicate timing record')
    busy = [int(r['sibling_busy_ticks']) for r in rows]
    print(f'## {name}\n')
    print(f"Paired with {reference}. Sibling {info['sibling']} accumulated {sum(busy)} busy "
          f"ticks across {sum(x>0 for x in busy)}/{len(busy)} samples.\n")
    print('| ID | Source | poly entry mod 64 | poly bytes |')
    print('|---|---|---|---|')
    for i,b in enumerate(info['builds']):
        p, q = [b['bench'+s]['symbols']['poly'] for s in ('0','32')]
        print(f"| {i} | `{b['source']}` | {p[0]%64}, {q[0]%64} | {p[1]} |")
    print('\n| Mix | ID | ns/call +0 | ns/call +32 | Ratio +0 | Ratio +32 | Verdict |')
    print('|---|---|---|---|---|---|---|')
    for mix in ('initial','shifted','equal'):
        regimes = ['initial','shifted'] if mix == 'equal' else [mix]
        for key in all_ids:
            cols,ratios,mid = [],[],[]
            for shift in (0,32):
                def times(i):
                    return [sum(t[i,r,shift,b] for r in regimes)/len(regimes)
                            for b in range(1,10)]
                paired = [x/y for x,y in zip(times(key),times(reference))]
                cols.append(stats([x/(info['repeat']*info['n']) for x in times(key)]))
                ratios.append(stats(paired))
                mid.append(median(paired))
            verdict = ('reference' if key==reference else 'faster' if max(mid)<0.95
                       else 'slower' if min(mid)>1.05 else 'tie')
            print('| '+' | '.join([mix,key,*cols,*ratios,verdict])+' |')
    print('\nDiagnostic medians across both placements in ns/call. '
          'Counters are differential estimates per complete call.\n')
    labels = [k[:-3] for k in rows[0] if k.endswith('_ns') and k!='full_ns']
    print('| Mix | ID | '+' | '.join(labels)+' | insns | cycles |')
    print('|'+'---|'*(len(labels)+4))
    for mix in ('initial','shifted'):
        for key in all_ids[:-1]:
            data = [r for r in rows if r['id']==key and r['regime']==mix]
            vals = []
            for label in labels:
                ns=[int(r[label+'_ns']) for r in data if r[label+'_ns']]
                vals.append(f"{median(ns)/(info['diagnostics_repeat']*info['n']):.3f}" if ns else '–')
            count=info['perf'][mix][int(key)]
            for k in range(2):
                delta = median(b[k]-a[k] for a,b in count)/(info['repeat']*info['n'])
                vals.append(f'{delta:.2f}')
            print('| '+' | '.join([mix,key,*vals])+' |')
    print()


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('name')
    p.add_argument('--reference', default='0')
    args=p.parse_args()
    report(args.name,args.reference)
