from check import *
import re
def dev():
    src=W/'base'
    patch=E/'patches/skip.patch'
    apply(src,[patch])
    try:
        start=time.monotonic()
        run('cargo','build','--release','--bin','rg','--locked','--offline','-j8',cwd=src)
        shutil.copy2(src/'target/release/rg',W/'skip')
        out=run('cargo','test','--workspace','--exclude','grep-pcre2','--lib','--tests','--locked','--offline','-j8',cwd=src)
        result=dict(build_and_test=time.monotonic()-start,passed=sum(map(int,re.findall(rb'ok\. (\d+) passed',out))))
    finally:run('git','apply','--reverse',patch,cwd=src)
    for a in ['original','skip']:
        calls=[]
        for i in range(3):
            trace=W/'stat'
            query(W/a,'dev',i,extra=['strace','-c','-o',trace,'-e','statx'])
            calls.append(int(next(s.split()[3] for s in trace.read_text().splitlines() if s.endswith(' statx'))))
        result[a]=dict(sha=sha(W/a),checks=validate(W/a),statx=calls,truth=[query(W/a,'dev',i,True) for i in range(3)])
    for k in ['checks','truth']:assert result['original'][k]==result['skip'][k]
    rng=random.Random(1501)
    trials=[]
    for _ in range(9):
        order=rng.sample(['original','skip'],2)
        trials.append(dict(order=order,times={a:[query(W/a,'dev',i) for i in range(3)] for a in order}))
    result['rounds']=trials
    dump(D/'dev.json',result)
    for x in [[0],[1],[2],[0,1]]:
        ratios=[sum(t['times']['skip'][k] for k in x)/sum(t['times']['original'][k] for k in x) for t in trials]
        print(x,st.median(ratios),sum(y<1 for y in ratios))
    print([result[a]['statx'] for a in ['original','skip']])
if __name__=='__main__':dev()
