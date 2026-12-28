"""Derive tables from reserve records. Run in the experiment root."""
from pathlib import Path
from statistics import median
import csv,json,sys
out=Path('results')
classes='dense sparse short carry error kernel'.split()

def ratio(rows,tag,base):
    def ratios(p,k):
        vals=[int(rows[s,p,tag][k])/int(rows[s,p,base][k]) for s in range(360701,360710)]
        m=median(vals)
        return m,median(abs(v-m) for v in vals)
    return {p:[ratios(p,k) for k in classes] for p in (0,32)}

def data(group):
    with (out/(group+'.csv')).open() as f:
        return {(int(r['seed']),int(r['pad']),r['tag']):r for r in csv.DictReader(f)}

def show(group):
    rows=data(group)
    print(group,len(rows),'sibling',sum(int(v['sibling_ticks']) for v in rows.values()))
    for tag in sorted({t for _,_,t in rows}):
        base='ref'
        if tag.startswith('M'): base='Mbase'
        med=ratio(rows,tag,base)
        print(tag,*['%.3f'%max(m[0] for m in pair) for pair in zip(*med.values())])

def tables(group):
    rows=data(group)
    with (out/(group+'.tsv')).open('w') as f:
        wr=csv.writer(f,delimiter='\t',lineterminator='\n')
        wr.writerow(['id','baseline','pad','class','median_ratio','MAD','median_ns_per_call'])
        for tag in sorted({t for _,_,t in rows}):
            bases=['Mbase' if tag.startswith('M') else 'ref']
            if tag in ('Atune','Dtune'): bases.append(tag[0]+'active')
            if tag in ('Ashift','Dshift'): bases.append(tag[0]+'dualLocal')
            if tag in ('Aactive','Dactive'): bases.append('Ashift' if tag[0]=='A' else 'DdualLocal')
            for base in bases:
                for p,stats in ratio(rows,tag,base).items():
                    for k,(m,d),calls in zip(classes,stats,[8,8,256,8,16,64]):
                        ns=median(int(rows[s,p,tag][k]) for s in range(360701,360710))/(190*calls)
                        wr.writerow([tag,base,p,k,f'{m:.4f}',f'{d:.4f}',f'{ns:.2f}'])

if __name__=='__main__':
    for g in sys.argv[1:]:
        show(g)
        tables(g)
