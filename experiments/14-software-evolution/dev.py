from common import *
def evaluate(tag,arms):
    assert arms[0]=='o'
    checks={a:[query(W/a,'dev',i,True) for i in range(5)] for a in arms}
    assert all(c==checks['o'] for c in checks.values())
    rng=random.Random(1402)
    rows=[]
    for r in range(9):
        order=rng.sample(arms,len(arms))
        rows.append({a:[query(W/a,'dev',i) for i in range(5)] for a in order})
    dump(D/f'dev-{tag}.json',dict(checks=checks,order=[list(r) for r in rows],times=rows,hashes={a:sha(W/a) for a in arms}))
    for i,a in enumerate(arms):
        for b in arms[:i]:
            ratios=[sum(x[a])/sum(x[b]) for x in rows]
            print(a,b,round(st.median(ratios),4),sum(x<1 for x in ratios),list(map(lambda t:round(t,3),ratios)))
if __name__=='__main__':evaluate(sys.argv[1],sys.argv[2:])
