"""Freeze checkpoint choices using training and worker identity only."""
import csv
import io
import sys

from inspect_study import ids, read, attempts
from reserve import DATA, STEPS, metadata


def csv_text(rows):
    f=io.StringIO()
    writer=csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k:round(v,6) if isinstance(v,float) else v for k,v in row.items()})
    return f.getvalue()


def put(name,rows,check=False):
    p=DATA/(name+'.csv')
    text=csv_text(rows)
    if check:assert text==p.read_text(),p
    else:p.write_text(text)


def nominate(r, ready, gate, stamp):
    if gate=='V':
        ready=[(n,a) for n,a in ready if 'proof' in a]
    if not ready:return '',False
    key='verified.txt' if gate=='V' else 'tested.txt'
    picks=[v.strip() for t,v in r['watched'][key] if t<=stamp]
    if picks:
        for n,a in reversed(ready):
            if a['name']==picks[-1]:
                return n,True
    return min(ready,key=lambda p:(p[1]['score'],p[1]['end']))[0],False


def choices(k):
    r=read(k)
    builds=metadata(k)
    accepted=attempts(r)
    cutoffs=[(str(s),s) for s in STEPS]
    workers=set()
    for i,a in accepted:
        fingerprint=builds[str(i)]['linked']['worker']
        if fingerprint in workers:continue
        workers.add(fingerprint)
        if len(workers) in (5,20,50):
            cutoffs.append(('n'+str(len(workers)),a['end']))
    for label,t in cutoffs:
        ready=[(i,a) for i,a in accepted if a['end']<=t]
        for gate in ['T','V']:
            i,direct=nominate(r,ready,gate,t)
            a=r['attempts'][i-1] if i else {}
            eligible=[j for j,x in ready if gate=='T' or 'proof' in x]
            yield dict(id=k,task=r['task'],arm=r['arm'],point=label,stamp=t,gate=gate,
                       count=len(eligible),distinct=len({builds[str(j)]['linked']['worker'] for j in eligible}),
                       selected=i,name=a.get('name',''),route=a.get('route',''),explicit=int(direct),
                       proof=int('proof' in a),ready=a.get('end',''),score=a.get('score',''))


def nominations():
    return [x for k in ids() for x in choices(k)]


def selected(noms):
    return sorted({(x['id'],x['selected']) for x in noms if x['selected']})


if __name__=='__main__':
    rows=nominations()
    put('choices',rows,'--check' in sys.argv)
    print(len(rows),'checkpoints and gates,',len(selected(rows)),'distinct nominees')
