"""Verify packet hashes and published verdicts. Costs are session elapsed seconds."""
from challenge import *
from statistics import median
def base(q):
    usage=q['usage'] or {}
    return dict(key=q['key'],start=q['start'],elapsed=q['elapsed'],cap=q['limit'],status=q['status'],
            **{k:usage.get(k,'') for k in ('input_tokens','cached_input_tokens','output_tokens','reasoning_output_tokens')})
def collect():
    jobs=[]
    reviews=[]
    for k in keys:
        qs={c:read('answers/'+k+c) for c in conditions(k)}
        audit=read('review/'+k)
        assert not audit['changed']
        assert cli.sha(files(k,'R')['listing'])==audit['initial']['listing']
        reviews.append(base(audit))
        order=audit['order']
        fs={str(i):qs[c]['watched']['proof.txt'] for i,c in enumerate(order) if 'proof.txt' in qs[c]['watched']}
        assert cli.sha(json.dumps(fs,indent=1))==audit['initial']['proofs.json']
        try:v=json.loads(audit['watched']['verdict.json'])['ratings']
        except (ValueError,KeyError):v={}
        assert set(v)<=set(fs)
        for c,q in qs.items():
            for name,contents in files(k,c).items():assert q['initial'][name]==cli.sha(contents)
            assert not q['changed']
            g,f=v.get(str(order.index(c)),['OPEN','OPEN'])
            assert g in ['YES','EXPR','OPEN'] and f in ['YES','OPEN','NA']
            text=q['watched'].get('proof.txt','')
            if k[0]!='T' and c!='F':f='NA'
            if f=='YES':assert g=='YES'
            jobs.append(dict(**base(q),program=k,arm=c,group=g,function=f,mask=order.index(c),
                        chars=len(text),reviewEnd=audit['start']/1e9+audit['elapsed']))
    ch=read('review/challenge')
    verdicts=json.loads(ch['watched']['verdict.json'])
    assert [x[0] for x in verdicts]==[challenges[i][0] for i in ch['order']]
    reviews.append(base(ch))
    reviews.append(base(read('review/scope')))
    return sorted(jobs,key=lambda q:q['start']),sorted(reviews,key=lambda q:q['start'])
def summary(jobs,reviews):
    cli.table(D/'jobs.csv',jobs)
    cli.table(D/'reviews.csv',reviews)
    for s in [jobs,reviews]:
        print(len(s),'sessions',round(sum(r['elapsed'] for r in s),3),'elapsed sum, killed',sum(r['status']!=0 for r in s))
    print('first to final',max(r['reviewEnd'] for r in jobs)-jobs[0]['start']/1e9)
    print('first to first group',min(r['reviewEnd'] for r in jobs if r['group']=='YES')-jobs[0]['start']/1e9)
    print('joint review cost',sum(r['elapsed'] for r in reviews if r['key'].split('-')[-1] in keys))
    curves=[]
    for c in 'RPCF':
        for subset in ('all','B','H','E','I'):
            selected=[j for j in jobs if j['arm']==c and (subset in j['program'] or subset=='all')]
            if not selected:continue
            print(c,subset,len(selected),sum(r['group']=='YES' for r in selected),sum(r['function']=='YES' for r in selected),round(sum(r['elapsed'] for r in selected),3),round(median(r['elapsed'] for r in selected),3))
            t=g=f=0
            for j in selected:
                t+=j['elapsed']
                g+=j['group']=='YES'
                f+=j['function']=='YES'
                curves.append(dict(arm=c,subset=subset,program=j['program'],elapsed=t,groups=g,functions=f))
    cli.table(D/'curves.csv',curves)
    for k in keys:
        print(k,*[(r['arm'],r['group'],r['function'],round(r['elapsed'],1)) for r in jobs if r['program']==k])
if __name__=='__main__':summary(*collect())
