from score import *

def finish(k,r,v):
    if v['ok']:return v
    q=index('jobs/'+k+r+'.json.gz')
    assert set(q['changed'])<=set(['map.json'])
    trials=[json.loads(l) for l in q['watched'].get('attempts','').splitlines()]
    if q['status'] or not trials:print(k,r,q['status'],q['commands'][-1][0][:150])
    rows=list(v['attempts'])
    elapsed=v['wall']+q['elapsed']
    verification=0
    for stamp,cost,h,res in trials:
        test=pair(k,'map',h)
        rows.append(test)
        verification+=test['wall']
        if test['ok']:
            assert res['ok']
            elapsed=v['wall']+stamp+verification
            break
    a=pack(rows)
    a.update(active=elapsed if a['ok'] else elapsed+verification,session=q['elapsed'],
             checks=sum(t[1] for t in trials))
    assert a['wall']+a['checks']<30
    print(k,r,a['ok'],round(a['active'],2))
    return a
def compile_phase(changed):
    src=index('later.json.gz' if changed else 'auto.json.gz')
    for k,m in src.items():
        for r in 'BD'+('S' if k in ('P3','R3','H3') else ''):
            v=m[r] if changed else m['C' if r=='D' else 'A']
            m[r]=finish(k,r,v)
        for r,v in m.items():assert v['wall']<30
    cli.write(D/('second.json.gz' if changed else 'first.json.gz'),src)
if __name__=='__main__':compile_phase('changed' in sys.argv)
