"""Offline identity, timing and sampling audit. No workers executed."""
from lower import D,ROOT,public,assign,session,sources,sys
from states import check
from bench import native,KEYS,W
from copy import deepcopy

def author_costs():
    out=[]
    for k in assign:
        a=session.read(D/(k+'.json.gz'))
        watched=a['watched']
        p=sources[k]
        assert p.read_text()==watched['saved']==watched['worker'+p.suffix]
        assert not a['changed']
        r=session.read(D/f'{k}.json')
        assert r['start_ns']>=a['received_ns']>=a['start']+float(watched['time'])*1e9
        out.append(dict(key=k,launch_ns=a['start'],freeze_s=float(watched['time']),
                        elapsed_s=a['elapsed'],status=a['status'],**a['usage']))
    print('Source author totals', {k:sum(r[k] for r in out) for k in out[0] if k not in ('key','launch_ns','status')})
    print('Parallel launch through retrieval, s',
          (max(r['launch_ns']+r['elapsed_s']*1e9 for r in out)-min(r['launch_ns'] for r in out))*1e-9)
    return out

def audit_times(task):
    reference=session.read(public/'data/native-pair.json')
    table=[]
    for run in ['native','repeat']:
        a=session.read(D/f'{run}-{task}.json')
        print(task,run,'wall after compilation',a['end']-a['start'],'children CPU',a['children_cpu_s'],'peak KiB',a['peak_child_kib'])
        assert set(a['keys'])==set(KEYS[task])
        assert a['keys'][0]==KEYS[task][0]
        for k in a['keys']:
            m=session.read(D/f'{k}.json')
            assert session.sha(sources[k.removesuffix('v')].read_bytes())==m['hash']
            for p,h in m['pads'].items():
                t=a['tests'][k][p]
                assert h==t['sha256']==native.sha(W/k/f'{p}.so')
                assert t['status']==0 and t['calls']==(5950 if task=='pair' else 782)
                if k in ('base','R1','R3'):assert h==reference['tests'][k][p]['sha256']
        assert native.summary(a['measures'],a['keys'])==a['summary']
        for cls in a['measures']['0']['classes']:
            for k in KEYS[task]:
                obs=[a['summary'][k]['cells'][f'{pad}/{cls}'] for pad in ['0','32']]
                assert all(v['n']==11 for v in obs)
                table.append(dict(task=task,run=run,workload=cls,key=k,
                    ns0=obs[0]['ns'],ns32=obs[1]['ns'],ratio0=obs[0]['ratio'],ratio32=obs[1]['ratio'],
                    slower_placement_ratio=max(v['ratio'] for v in obs)))
            row=min(table[-len(a['keys']):],key=lambda r:r['slower_placement_ratio'])
            print(cls,row['key'],round(row['slower_placement_ratio'],4))
    return table

def controls():
    a=session.read(D/'states.json.gz')
    targets=[('R1','vec',0,3,1),('P1','vec',6,1,1),('P2','regs','rdi',None,8),
             ('P3','regs','eflags',None,1),('P4','vec',4,2,1),('P5','vec',0,1,1),
             ('Q1','regs','r11',None,1),('Q2','regs','r11',None,1)]
    for k,field,r,lane,delta in targets:
        row=deepcopy(next(t for t in a['items'] if t['case']['key']==k))
        c,s=row['case'],row['obs']
        check(c,s)
        branch=next(t for t in reversed(s['stops']) if t['pc']==int(c['branch_hex'],16))
        if lane is None:branch[field][r]^=delta
        else:
            old=branch[field][r][lane]
            branch[field][r][lane]=old^delta
        try:check(c,s)
        except AssertionError:continue
        raise ValueError(k)
    print('Perturbed samples rejected',len(targets))

if __name__=='__main__':
    authors=author_costs()
    timings=audit_times('pair')+audit_times('scan')
    combos=[session.read(D/f'{k}.json') for keys in KEYS.values() for k in keys]
    print('build s, CPU s',sum(r['elapsed'] for r in combos),sum(r['cpu_s'] for r in combos))
    controls()
    if '--write' in sys.argv:
        session.table(D/'authors.csv',authors)
        session.table(D/'timings.csv',timings)
    else:
        for file,rows in [('authors',authors),('timings',timings)]:
            assert session.records(D/(file+'.csv'))==[{k:str(v) for k,v in r.items()} for r in rows]
