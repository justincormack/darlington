"""Source reading ledger. Attempt IDs zero based. No hidden inputs needed."""
from review27 import *

# Campaign reading, before reserve measurements. A default describes every
# recorded attempt in the campaign unless overridden in exception().
ledger={
    'prefix': 'bitmap-HD1 bitmap-AD1 bitmap-MD1 bitmap-AD2 bitmap-HD2 bitmap-MD2 bitmap-MD3 bitmap-AD3 bitmap-HD3',
    'scan': 'bitmap-ML1 bitmap-AL1 bitmap-HL1 bitmap-AL2 bitmap-ML2 bitmap-HL2 bitmap-ML3 bitmap-HL3 bitmap-AL3',
    'emit':'compact-ML1 compact-HL1 compact-AL1 compact-SL1 compact-TL1 compact-TL2 compact-AL2 compact-SL2 compact-ML2 compact-HL2 compact-HL3 compact-SL3 compact-AL3 compact-ML3 compact-TL3',
    'permute':'compact-MD1 compact-HD1 compact-AD1 compact-SD1 compact-TD1 compact-HD2 compact-AD2 compact-SD2 compact-TD2 compact-MD2 compact-AD3 compact-SD3 compact-TD3 compact-MD3 compact-HD3',
    'repair':'compact-SR1 compact-TR1',
}
def exception(k,i,s):
    if k.endswith('R1') and 'vpermd' in s:return 'repair-permute'
    if '_mm256_testz' in s and 'permutevar' in s:return 'blocks'
    if ('vptest' in s or '.Lmixed' in s) and 'vpermd' in s:return 'blocks'
def classify(k,i,a,starter):
    if a['src']==starter:return 'start'
    family=exception(k,i,a['src'])
    if not family:
        family,=[f for f,s in ledger.items() if k in s.split()]
    return family

def activity(fam,narrow=False):
    if fam=='repair' or (fam=='repair-permute' and not narrow):return 'R'
    if fam in ('emit','scan') or (fam=='permute' and narrow):return 'L'
    if fam=='start':return ''
    return 'D'

def nominate(r):
    t,arm,v,block,cpu=r['job']
    baseline=statistics.geometric_mean(times(r['baseline'])) if r['baseline'] else None
    def check(a):
        if arm=='S' and 'obj' in a:
            with tempfile.TemporaryDirectory() as tmp:
                d=Path(tmp)
                (d/'kernel.s').write_text(a['src'])
                run(d,*command('s'))
                assert sha((d/'kernel.o').read_bytes())==a['obj']
                return check27.check(d/'kernel.o',ROOT/'compact/interface.json')['result']
        if arm=='T' and 'check' in a:return a['check']['result']
        return ''
    k=r['key']
    attempts=[]
    for i,a in enumerate(r['attempts']):
        fam=classify(k,i,a,r['starter'])
        status=check(a)
        attempts.append(dict(family=fam,activity=activity(fam),check=status))
    def pick(deadline,mode):
        pool=[(baseline,-1)] if baseline else []
        for i,(a,c) in enumerate(zip(r['attempts'],attempts)):
            if a['elapsed']>deadline or 'score' not in a:continue
            if activity(c['family'],mode=='narrow')!=v:continue
            if mode=='enforce' and arm=='S' and c['check']!='accepted':continue
            if not a['ok'] and mode!='empirical':continue
            pool.append((a['score'],i))
        return min(pool)[1] if pool else None
    return dict(attempts=attempts,baseline=baseline,
        picks={f'{mode}{lim}':pick(lim,mode) for mode in ('live','empirical','enforce','narrow') for lim in (EARLY,LIMIT)})
def nominate_all():
    records={key(*j):nominate(result(key(*j))) for j in jobs()}
    write(DATA/'nominations.json',records)
if __name__=='__main__':nominate_all()
