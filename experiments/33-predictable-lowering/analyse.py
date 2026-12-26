"""Score frozen structural commitments independently of runtime."""
from cohorts import *
from statistics import median
def shape(link,task):
    fs=link['functions']
    rows=[row for f in fs.values() for row in f['rows']]
    op=Counter(m for _,m,s in rows)
    calls=op['call']
    addresses={v['addr'] for name,v in fs.items() if name!='work'}
    # An out-of-line tail transfer still crosses an abstraction boundary.
    calls+=sum(m=='jmp' and s.startswith('0x') and int(s,16) in addresses for _,m,s in fs['work']['rows'])
    edge=(calls==0 and len(fs)==1) if task!='T' else (calls>=1 and len(fs)==2)
    sizes=Counter(s.split('ptr [')[0].split()[-1] for _,m,s in rows if m not in ('nop','lea') and 'ptr [' in s)
    stores=sum(s.startswith('ymmword ptr [') and m.startswith('vmov') for _,m,s in rows)
    if task=='B':
        operations=op['vpshufb']>=2 and all(op[m]>0 for m in ['vpaddb','vpsadbw','vpaddq'])
    elif task=='T':
        operations=op['popcnt']>0 and op['call']>0
    else:
        operations=bool(op['vmovmskpd'] and (op['vpermd'] or op['vpermps']) and op['vpaddq'] and op['popcnt'] and stores)
    return dict(edge=int(edge),ops=int(operations),calls=calls,functions=len(fs),full_stores=stores,
                memory=str(dict(sizes)),instructions=len(rows),text=link['text'],entry=fs['work']['addr'],sha=link['sha'])
def score():
    times={r['key']:r for r in cli.records(ROOT/'native/results.csv')}
    out=[]
    for f in sorted((D/'build').glob('*.gz')):
        r=cli.read(f)
        raw=r.get('input',{})
        for key,c in r['cases'].items():
            post=c.get('post',{})
            z=dict.fromkeys('edge ops calls functions full_stores memory instructions text entry sha'.split(),'')
            links=c.get('links',{})
            checked=qual=0
            if links:
                z=shape(links['0'],key[0])
                assert all(shape(links['32'],key[0])[k]==z[k] for k in ['edge','ops','text','functions'])
                assert links['32']['functions']['work']['addr']==z['entry']+32
                checked=int(times[key]['checked'])
                qual=int(times[key]['qualified'])
            no_record=int(post['aggregate']==0) if post else ''
            structural=int(bool(links and z['edge'] and z['ops'] and no_record==1))
            b=times.get(key,{})
            out.append(dict(key=key,source=r['source'],raw_sha=raw.get('sha'),raw_calls=raw.get('calls'),
                 raw_alloca=raw.get('alloca'),post_sha=post.get('sha'),post_calls=post.get('calls'),
                 post_alloca=post.get('alloca'),no_record=no_record,**z,build=int(bool(links)),
                 structural=structural if post else '',checked=checked,performance=qual,
                 verdict=b.get('verdict','build_failed'),worst=b.get('worst',''),
                 worst_cell=b.get('worst_cell',''),joint=structural*qual if post else ''))
    cli.table(D/'matrix.csv',out)
    return {v['key']:v for v in out}
def summarize(table):
    rows=[]
    for suffix in ['', 'expand']:
        for n in names if not suffix else ['BE','CE']:
            b=table[n+('base' if not suffix else suffix)+'R3']
            trials=[table[n+edit+suffix+'R3'] for edit in edits[:-1]]
            row=dict(arm=n+suffix,base_structural=b['structural'],base_runtime=b['verdict'],n=len(trials))
            for k in ['edge','ops','no_record','structural','checked','performance','joint']:
                row[k]=sum(t[k] for t in trials)
            for k in ['raw_sha','post_sha','sha']:
                row[k+'_unchanged']=sum(t[k]==b[k] for t in trials)
            row['distinct_with_base']=len({t['sha'] for t in [b,*trials]})
            row['unresolved']=sum(t['verdict']=='unresolved' for t in trials)
            bad=max([b,*trials],key=lambda r:float(r['worst'] or 0))
            row.update(worst_key=bad['key'],worst_cell=bad['worst_cell'],ratio=bad['worst'],
                       qualifies=int(b['joint'] and row['joint']==6))
            rows.append(row)
    cli.table(D/'edits.csv',rows)
def author_cost():
    rows=[]
    for n in names:
        total=0
        for phase in ['base','edits','even','base2','base3']:
            p=D/'authors'/f'{n}-{phase}.json.gz'
            if not p.exists():continue
            q=cli.read(p)
            assert not q['changed']
            side=phase in ('base2','base3')
            if not side:total+=q['elapsed']
            files=[s for s in q['watched'] if s.endswith('.'+ext[n[1]])]
            for f in files:
                label=phase if phase.startswith('base') else f.split('.')[0]
                assert q['watched'][f]==(SRC/f'{n}{label}.{ext[n[1]]}').read_text()
            rows.append(dict(arm=n,phase=phase,seconds=round(q['elapsed'],3),
                  cumulative_primary_s='' if side else round(total,3),rc=q['status'],files=len(files),
                  bytes=sum(len(q['watched'][s].encode()) for s in files),**(q['usage'] or {})))
    cli.table(D/'author.csv',rows)
if __name__=='__main__':
    summarize(score())
    author_cost()
