"""Generate a compact block-level appendix without pooling timings across tasks."""
from analyse27 import *

def publish():
    out=[]
    def header(cols):
        out.extend(['',f'| {cols} |','| '+ ' | '.join('---' for _ in cols.split('|'))+' |'])
    def row(*cols):out.append('| '+' | '.join(map(str,cols))+' |')
    def fmt(x):return f'{x:.3f}' if x is not None else 'failed'
    out.append('# Experiment 27 results by block')
    out.append('\nThese are the live decisions. Lower ratios are faster. Each row in the first two tables is one independent campaign. A starter is denoted by a dash. Attempt indices start at zero. Common compares delivery to the fixed Rust start. First uses the initial calls in fresh processes. Bytes count reached candidate instructions at the original placement. The [full table](data/deliveries.csv) includes counterfactuals.')
    for task in ['compact','bitmap']:
        out.append('\n## '+task.title())
        header('Arm and block | 42 s pick | Ratio | 84 s pick | Ratio | First | Common | Pad 0 | Pad 32 | Bytes')
        for j in sorted(jobs()):
            if j[0]!=task or j[2]=='R':continue
            early,late=[outcome(j,lim=x) for x in [EARLY,LIMIT]]
            def pick(r):
                if not r['ok']:return 'failed'
                return r['id'].split('.')[-1] if r['changed'] else '–'
            row(key(*j).split('-')[1],pick(early),fmt(early['ratio']),pick(late),
                *(fmt(late[z]) for z in ['ratio','first','common','ratio0','ratio32']),
                placement(late['id'],0)['size'] if late['ok'] else '')
    out.append('\n## Interactions')
    out.append('\nD and L are natural log gain differences. I = D − L. Positive I favours Rust more in discovery than in refinement. A star means at least one failure with zero gain assigned in that contrast.')
    header('Task | Contrast | Block | 42 s D | 42 s L | 42 s I | 84 s D | 84 s L | 84 s I')
    effects=[list(contrasts([outcome(j,lim=lim) for j in jobs()])) for lim in [EARLY,LIMIT]]
    for e,l in zip(*effects):
        row(e['task'],e['contrast'],e['block'],*(fmt(r[z])+('' if r['complete'] else '*') for r in [e,l] for z in ['D','L','interaction']))
    out.append('\n## Search effort')
    out.append('\nTotals by task and arm over the six optimisation campaigns each. Submitted counts all recorded attempts, then come completed builds, scored public runs and activity-eligible on-time runs. Linked counts unique fingerprints across all builds per arm and task. Public win is median seconds to the first eligible ≥5% time saving, conditional on observing one. Censored gives the number of campaigns without such a submission. Killed counts CLI time limits even when a candidate already qualified. Build and check seconds are summed in-session wall time.')
    header('Task | Arm | Submitted | Built | Scored | Eligible | Linked | Public win | Censored | Killed | Build s | Check s')
    sess=list(sessions())
    for task,arm in sorted({(s['task'],s['arm']) for s in sess}):
        batch=[s for s in sess if s['task']==task and s['arm']==arm and s['activity']!='R']
        wins=[s['first_public_win'] for s in batch if s['first_public_win']!=None]
        unique={r['graph'] for s in batch for r in replay_data()[s['k']][1:] if 'graph' in r}
        row(task,arm,*(sum(s[z] for s in batch) for z in ['attempts','evaluated','valid','eligible']),len(unique),
            fmt(median(wins)) if wins else '–',len(batch)-len(wins),sum(s['status']==-9 for s in batch),
            *(fmt(sum(s[z] for s in batch)) for z in ['build_seconds','check_seconds']))
    (ROOT/'results.md').write_text('\n'.join(out)+'\n')
if __name__=='__main__':publish()
