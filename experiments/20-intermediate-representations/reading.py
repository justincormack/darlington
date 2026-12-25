"""Look for complete file text in recorded command results, independent of imports."""
from score import *
def reading():
    rows=[]
    for block in read(D/'freeze.json')['blocks']:
        for j in block:
            k,t=j['id'],j['task']
            r,x=observations(k)
            row=dict(id=k,task=t,arm=j['arm'])
            output='\n'.join(v[2] for v in x['events'] if len(v)==3)
            for file in ('Steps.lean','Claims.txt','Proofs.lean'):
                label=file.split('.')[0]
                text=(E/t/file).read_text().strip()
                row[label]=int(text in output) if file in r['initial'] else None
            rows.append(row)
    return rows
if __name__=='__main__':table(D/'displayed.csv',reading())
