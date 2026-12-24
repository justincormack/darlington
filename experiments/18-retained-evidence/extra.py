from evaluate import *
def extra():
    meta=load(D/'checks.json')
    out={}
    for x,_ in sessions():
        t,k=x['task'],x['id']
        if not meta[t][k]['ok']:continue
        d=W/'bench'/t/k
        shutil.copyfile(E/'extra.rs',d/'extra.rs')
        assert sha(d/'update.rs')==x['sha']
        cmd=['rustc','+1.99.1','--edition=2024','-O','extra.rs']
        if t in ['correction','unique']:cmd+=['--cfg',dict(correction='corrected',unique='distinct')[t]]
        sp.run(cmd,cwd=d,capture_output=True,check=True)
        p=sp.run(['./extra'],cwd=d,capture_output=True,timeout=20)
        out[k]=dict(ok=p.returncode==0,error=p.stderr.decode()[:400])
    save(D/'extra.json',out)
if __name__=='__main__':extra()
