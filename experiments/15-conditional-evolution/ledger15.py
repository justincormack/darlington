"""Every branch decision and each distinct shared validation, including the rejected control."""
from measure import *
import csv
def records():
    return [load(file(i)) for i in range(31)]
def ledger15(output):
    rows=records()
    assert digest(''.join(r['rev']+'\n' for r in rows).encode())==(D/'history.sha').read_text().split()[0]
    assert len({r['rev'] for r in rows})==31
    state=[]
    gates=[]
    for i,r in enumerate(rows):
        assert r['prev']==(rows[i-1]['rev'] if i else None)
        assert r['step']==i and r['order']==('CB' if i%2 else 'BC')
        assert r['opened']<r['predicted']<=r['decided']<r['sealed']
        if i:assert r['opened']>rows[i-1]['sealed']
        ref=r['tests'][r['A']['proposal']]
        for a in ['A','B','C','stale']:
            x=r[a]
            if a in 'BC':
                assert x['edit']==sha(selected(a,i))
                assert x['policy']==sha(current(a,i-1))
                assert x['decision']['review']==(i==15)
                if i==15:
                    assert x['merged']==r['stale']['proposal']
                    assert x['review']==sha(response(a,i)/'decision.txt')
                    assert x['updated']==sha(current(a,i)) and not x['recheck']['review']
            g=r['tests'][x['proposal']]
            assert x['valid']==(a!='stale' or i<15)
            assert [j for j,(base,obs) in enumerate(zip(ref['edges'],g['edges'])) if base!=obs]==([] if x['valid'] else [1])
            assert g['counts']==ref['counts'] and not g['counts'][1]
            for k,v in g['witness'].items():
                hidden=k=='default' or (k=='--no-require-git' and x['valid'])
                assert v==[0,('' if hidden else 'src/local\n')+'src/public\n','']
            decision=x.get('decision',{})
            state.append([i,a,r['rev'],x.get('merged','-'),x['proposal'],int(x['valid']),
                          int(decision.get('review',False)),int('repair' in x),
                          x.get('merge',0),x.get('check',0),x.get('repair',0),decision.get('reason','')])
        for tree,g in r['tests'].items():
            arms=[a for a in ['A','B','C','stale'] if r[a]['proposal']==tree]
            gates.append([i,'+'.join(arms),tree,*g['counts'],int(g['edges']==ref['edges']),
                          int(g['witness']==ref['witness']),g['wall'],g['binary']])
    table(output,'states','step arm upstream merged delivered valid review repair merge_s check_s repair_s prediction',state)
    table(output,'gates','step arms tree passed failed ignored edges witness seconds debug_sha',gates)
if __name__=='__main__':ledger15(D)
