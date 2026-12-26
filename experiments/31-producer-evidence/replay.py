"""Recompute primary decisions and bindings, including failed attempts, directly from the archive."""
from summarize import *
from pilot import run as pilot

def replay():
    pilot()
    for k,info in index('manifest.json').items():
        assert info['hash']==hashfile(R/'src'/info['source'])
        assert info['buildScript']==hashfile(R/'build.py')
        assert all(hashfile(W/k/(p+'.so'))==h for p,h in info['pads'].items())
        source=archive(k)['watched']['saved.'+assign[k[:2]][0]]
        assert source==(R/'src'/(k[:2]+'.'+assign[k[:2]][0])).read_text()
    for rec in index('trace.json.gz')['items']:
        stops=[(c,s) for c in rec['obs']['calls'] for s in c['stops']]
        for (c,s),ws in zip(stops,rec['witnesses'],strict=True):
            m=c['n'] if rec['case']['op']=='bitmap' else max(c['n']-1,0)
            h=rec['case']['headers'][s['offset']]
            assert any(all(expr(e,dict(x=c['x'],y=c['y'],n=c['n'],m=m,i=i))==0
                           for e in h.get('where',[])) for i in ws)
    attempts={}
    for name in ['first','second']:
        for k,m in index(name+'.json.gz').items():
            for r,v in m.items():
                assert v['ok']==v['attempts'][-1]['ok']
                for a in v['attempts']:
                    assert a['ok']==all(b['ok'] for b in a['batch'])
                    for b in a['batch']:
                        ident=b['inputs']
                        assert ident['key']==k
                        assert b['binding']==digest([ident,b['ok'],b.get('headers')])
                        attempts[b['binding']]=ident
    for binding,v in attempts.items():
        a=once(v['key'],v['pad'],v['mode'],v['proposal'])
        assert a['binding']==binding,(v['key'],v['mode'],a.get('reason'))
    print(len(attempts),'distinct receipts verified')
    analyze()
if __name__=='__main__':replay()
