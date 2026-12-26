"""One observation per lineage and change. Keep machine and human proxies separate."""
from cohorts import *
def costs():
    authors=cli.records(D/'author.csv')
    jobs=cli.records(ROOT/'proof/data/jobs.csv')
    reviews=cli.records(ROOT/'proof/data/reviews.csv')
    rows=[]
    for rep in 'HEI':
        cum=check=review=0.
        for phase in ['base','edits','even','alloc']:
            for task in 'C' if phase=='even' else 'BCT':
                n=task+rep
                design=sum(float(a['seconds']) for a in authors if a['arm']==n and a['phase']==phase)
                selection=[n+e for e in edits] if phase=='edits' else [n+'alloc' if phase=='alloc' else 'D'+rep+'base' if phase=='even' else n+'base']
                logs=[]
                for label in selection:
                    a=cli.read(D/'build'/(label+'.json.gz'))
                    c=a['cases'][label+('Rb' if phase=='alloc' else 'R3')]
                    logs+=a['front']+c['log']
                sums={s:sum(v['wall'] for v in logs if v['stage']==s) for s in ['front','middle','backend','link','inspect']}
                work=[q for q in jobs if q['program']==n and phase=='base']
                proof=lambda a:sum(float(v['elapsed']) for v in work if v['arm']==a)
                joint=sum(float(q['elapsed']) for q in reviews if q['key']=='review-'+n and phase=='base')
                cum+=design
                check+=proof('R')+proof('F')
                review+=joint
                rows.append(dict(rep=rep,phase=phase,task=task,implementation=design,cum_implementation=round(cum,3),
                                 recovered=round(proof('R'),3),full_extra=round(proof('F'),3),
                                 cum_recovered_and_full=round(check,3),joint_review=round(joint,3),
                                 cum_joint_review=round(review,3),fresh_argument=int(bool(work)),
                                 **{s:round(t,6) for s,t in sums.items()},
                                 cpu_with_inspection=round(sum(v['cpu'] for v in logs),6),peak_kib=max(v['rss'] for v in logs)))
    cli.table(D/'costs.csv',rows)
if __name__=='__main__':costs()
