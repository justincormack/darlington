"""Compute gate, effort and family summaries, preserving the actual unit of replication."""
from design import *
from grade import grades
from performance import ratios
import csv, re
def table(file,rows):
    with file.open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        for row in rows:w.writerow({k:round(v,5) if isinstance(v,float) else v for k,v in row.items()})
def labels(s):
    return [j['id'] for wave in schedule() for j in wave if j['stage']==s]
def dispatch_result(row):
    return row.get('retry',row.get('dispatch',{}))
def gates(k,rt=None,banned=()):
    r=readrun(k)
    gs=grades(k)
    verified=[];fast=[]
    for n,g in enumerate(gs,1):
        if not g['ok']:continue
        key=f'{k}-{n}'
        if g['time']==0 or key in banned:continue
        if r['stage'] in ['mask','port']:
            p=runpath(k)/f'build{n}.json'
            if not p.exists() or not dispatch_result(load(p)).get('ok'):continue
        verified.append(n)
        if rt is not None and max(rt[key])<=2:fast.append(n)
    return verified,fast
def outcome(k,rt=None,banned=()):
    r=readrun(k)
    gs=grades(k)
    verified,fast=gates(k,rt,banned)
    u=r['usage']
    forecast=r['forecast'][0][0] if r['forecast'] else None
    edits=[ts for ts,_ in r['drafts'] if ts>0]
    first=lambda name:next((g['time'] for g in gs if g.get(name)),None)
    def when(vals):return gs[vals[0]-1]['time'] if vals else None
    def at(vals):return vals[0] if vals else None
    firsttime=when(verified)
    # The previous source can still compile. Only count edited snapshots
    # with evidence of the newly requested representation or extension.
    def has_variant(text):
        if r['stage'] in ('blocks','merge','both'):
            return bool(re.search(r'Array Nat ×|/ *2|>>> *1',text))
        if r['stage'] in ('mask','port'):return 'useMask' in text and 'maskedIndex' in text
        if r['stage']=='drain':return 'def batched' in text
        return True
    executable=next((g['time'] for g,(_,src) in zip(gs,r['drafts'])
               if g['time']>0 and g.get('target') and has_variant(src)),None)
    guard=next((ts for (ts,src),g in zip(r['drafts'],gs) if ts>0 and g.get('compiled')
                and re.search(r'\b(?:theorem|lemma)\s+maskDomain\b',src)),None)
    return dict(id=k,stage=r['stage'],arm=r['arm'],block=r['block'],parent=r['parent'],
        seconds=r['elapsed'],timeout=int(r['timeout']),drafts=len(gs),edits=len(edits),
        forecast=forecast,first_edit=edits[0] if edits else None,
        early=int(forecast!=None and edits and forecast<edits[0]) if forecast and edits else 0,
        reference=first('reference'),executable=executable,guard=guard,verified=at(verified),fast=at(fast),
        passV=int(bool(verified)),passF=int(bool(fast)),finalV=int(len(gs) in verified),finalF=int(len(gs) in fast),
        firstV=firsttime,firstF=when(fast),chargeV=firsttime if verified else r['budget'],
        chargeF=when(fast) if fast else r['budget'],
        after_executable=firsttime-executable if firsttime is not None and executable is not None else None,
        commands=sum(len(e)==3 for e in r['events']),
        trained=int(any('sh train' in e[0] for e in r['events'] if len(e)==3)),
        cached=u['cached_input_tokens'] if u else None,output=u['output_tokens'] if u else None,
        uncached=u['input_tokens']-u['cached_input_tokens'] if u else None,
        reasoning=u.get('reasoning_output_tokens') if u else None,
        replay=sum(g.get('build',0)+g.get('checking',0) for g in gs),
        native=sum(load(p)['seconds'] for p in runpath(k).glob('build*.json')))
def segment(rows,s,arm):return [r for r in rows if r['stage']==s and r['arm']==arm]
def total(rs,k):return sum(r[k] for r in rs) if all(r[k]!=None for r in rs) else None
def average(rs,k):
    val=total(rs,k)
    return val/len(rs) if val!=None else None
measures=['seconds','chargeV','chargeF','uncached','cached','output','replay','native']
flags=['passV','passF','finalV','finalF','timeout']
def score(out):
    rt=ratios()
    excluded=load(D/'review.json')['excluded']
    rows=[outcome(k,rt,excluded) for s in stages for k in sorted(labels(s))]
    table(out/'attempts.csv',rows)
    lookup={r['id']:r for r in rows}
    cells=[]
    for s in stages:
        for a in 'ABCD':
            rs=segment(rows,s,a)
            cells.append(dict(stage=s,arm=a,**{k:total(rs,k) for k in flags},
                              **{k:average(rs,k) for k in measures},metered=sum(r['output']!=None for r in rs)))
    table(out/'cells.csv',cells)
    costs=[];routes=[]
    for b in '1234':
        for a in 'ABCD':
            prefix=b+a
            by={s:lookup[prefix+s] for s in stages}
            for n in range(1,7):
                rs=[by[s] for s in stages[:n]]
                costs.append(dict(history=prefix,arm=a,step=n,stage=stages[n-1],
                                  **{k:total(rs,k) for k in flags+measures}))
            for gate in ['V','F']:
                cost='charge'+gate
                passed='pass'+gate
                siblings=all(by[s]['final'+gate] for s in ['blocks','policy'])
                both=by['both'];merge=by['merge']
                routes.append(dict(history=prefix,arm=a,gate=gate,parents=int(siblings),
                    merge=merge[passed],direct=both[passed],integrate=merge[cost],combined=both[cost],
                    saving=both[cost]-merge[cost] if merge[passed] and both[passed] else None,
                    full_merge=sum(by[s][cost] for s in ['flat','blocks','policy','merge']),
                    full_direct=by['flat'][cost]+both[cost]))
    table(out/'history.csv',costs)
    table(out/'routes.csv',routes)
    table(out/'runtime.csv',[dict(draft=k,**dict(zip(['power','edge','sparse','burst'],v)),worst=max(v),
                                bytes=load(runpath(k.split('-')[0])/('build'+k.split('-')[1]+'.json'))['size']) for k,v in rt.items()])
if __name__=='__main__':score(D)
