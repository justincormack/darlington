"""Account for integration, delivery, first preparation, canaries and rollback."""
from switch import *
import csv
def table(out,name,labels,rows):
    with (out/(name+'.csv')).open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(labels.split())
        for row in rows:w.writerow([round(x,7) if isinstance(x,float) else x for x in row])
def pricing():
    prices={}
    for r in load(D/'checks.json'):
        i,a=r['step'],r['mode']
        rec=load(record(i,MODES[a][0]))
        assert rec['sha']==r['sha']
        prices[i,a]=r['seconds']+(0 if a=='F' else rec['build_s']+rec['gate']['seconds'])
    return prices
def account(out):
    seq=load(D/'schedule.json')
    prices=pricing()
    entries=[]
    totals=[]
    outcomes=[]
    for rep in range(N):
        log=load(D/'runs'/f'{rep}.json')
        assert len(log['events'])==len(seq)*len(POLICIES)
        for p in POLICIES:
            events=[x for x in log['events'] if x['policy']==p]
            seen=set()
            costs=[]
            for r,event in zip(seq,events,strict=True):
                i,e,a=r['step'],r['epoch'],r['choice']
                mode='R' if p=='A' else ('F' if p=='D' and a=='M' else a)
                switch=r['switch'] and p!='A'
                active=switch or r['release']
                assert not (switch and r['release'])
                assert (event['epoch'],event['step'],event['mode'])==(e,i,mode)
                assert (event['activate_s']>0)==active
                assert event['sha']==load(record(i,MODES[mode][0]))['sha']
                need=i not in seen and (p=='C' or mode=='M')
                assert event['prepare']==need
                if need:seen.add(i)
                if 'state' in event:
                    expected=a if p=='B' else ('M' if i in seen else 'R')
                    assert event['state']==expected
                source,activate=event['source_s'],event['activate_s']
                advance=prices[i,'M'] if need else (prices[i,'F'] if p=='D' and r['release'] else 0)
                total=source+activate+advance
                costs.append([source,activate,advance,total,total if switch else 0])
                entries.append([rep,p,e,i,mode,int(switch),int(need),source,activate,advance,total])
            totals.append([rep,p,*[sum(x) for x in zip(*costs)],max(x[-1] for x in costs)])
        for d in log['drill']:
            a='R' if d['policy']=='D' else 'M'
            assert not d['failed']['accepted'] and d['back']['accepted']
            assert d['failed']['sha']==load(record(21,a))['sha']
            assert d['failed']['expected']==load(record(30,a))['sha']
            assert d['back']['sha']==load(record(30,'R'))['sha']
            outcomes.append([rep,d['policy'],d['reject_s'],d['recover_s'],d['reject_s']+d['recover_s']])
    table(out,'events','rep policy epoch step mode switch new_M source_s activate_s additional_s total_s',entries)
    table(out,'drill','rep policy reject_s recovery_s total_s',outcomes)
    labels='policy source_s activate_s additional_s total_s switches_s longest_switch_s'
    table(out,'runs','rep '+labels,totals)
    summary=[]
    for p in POLICIES:
        filtered=[r[2:] for r in totals if r[1]==p]
        summary.append([p,*[st.median(x) for x in zip(*filtered)]])
    table(out,'cost',labels,summary)
    common=sum(prices[i,'R'] for i in STEPS)
    if out==D:print('common',common,'fallback medians',[st.median(x[j] for x in outcomes) for j in [-3,-2,-1]])
    return {row[0]:row[4] for row in summary}
if __name__=='__main__':account(D)
