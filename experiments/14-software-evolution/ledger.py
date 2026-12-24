"""Flatten the ordered record, preserving escalations independently of dispositions."""
from common import *
import csv,collections
def table(dest,name,head,rows):
    with (dest/(name+'.csv')).open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(head.split())
        w.writerows(rows)
def steps():
    return [load(D/'steps'/f'{i:02}.json') for i in range(51)]
def ledger(dest):
    refs=steps()
    assert digest(''.join(x['rev']+'\n' for x in refs).encode())==(D/'history.sha').read_text().split()[0]
    events=[]
    branches=[]
    policy={a:sha(E/'maintainers'/a/'policy.py') for a in 'BC'}
    for i,r in enumerate(refs):
        assert r['step']==i and r['parent']==(refs[i-1]['rev'] if i else None)
        assert r['order']==('CB' if i%2 else 'BC')
        for a in 'ABC':
            x=r[a]
            g=x['gate']
            assert g['fixtures']==r['A']['gate']['fixtures'] and g['counts'][1]==0
            assert g['counts']==r['A']['gate']['counts']
            branches.append([i,a,r['rev'],x['proposal'],r['lock'],*g['counts'],g['fixtures'],x.get('shared','-'),
                             x.get('merge',0),x.get('check',0),0 if 'shared' in x else g['seconds']])
            if a=='A':continue
            assert x['policy']==policy[a]
            if x['decision']['review']:
                assert x['review']==sha(D/'reviews'/f'{i:02}-{a}.txt')
            if 'updated' in x:
                assert not x['recheck']['review']
                policy[a]=sha(E/'maintainers'/a/f'{i:02}.py')
                assert policy[a]==x['updated']
            for name,path in [('pool','gitignore.rs'),('exclude','dir.rs')]:
                reason=x['decision'][name]
                human=reason.lower().startswith(('hold','check','compare','inspect','revisit','review'))
                code='initial' if not i else 'unchanged'
                evidence='rechecked'
                if human:evidence='repaired check' if 'updated' in x else 'manual revalidation'
                events.append([i,a,name,code,'active',evidence,int('crates/ignore/src/'+path in r['paths']),
                               int(any(p.startswith('crates/globset/src/') for p in r['paths'])),reason])
    table(dest,'branches','step arm upstream tree lock passed failed ignored fixtures shared merge_s check_s gate_s',branches)
    table(dest,'events','step arm edit code disposition evidence file_changed globset_changed reason',events)
if __name__=='__main__':ledger(D)
