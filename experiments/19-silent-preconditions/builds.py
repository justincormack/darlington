"""Build and run upstream tests in an exclusive study directory."""
from packets import *
import re
source=W/'app'
src=source/SRC
env=dict(os.environ,RUSTUP_TOOLCHAIN='1.99.1',LC_ALL='C',GIT_CEILING_DIRECTORIES=str(W))
for name in ['CARGO_TARGET_DIR','RUSTFLAGS','RIPGREP_CONFIG_PATH','CARGO_ENCODED_RUSTFLAGS']:
    env.pop(name,None)
def setup():
    source.mkdir()
    sp.run(['tar','xf','-','-C',source],input=git('archive',OLD),check=True)
    shutil.copy(M/'policy.rs',src)
    f=src/'lib.rs'
    f.write_text(change(f.read_text(),'mod dir;', 'mod dir;\nmod selection;\nmod policy;'))
    (W/'bin').mkdir()
def build(t,k,s):
    (src/'selection.rs').write_text(selection(t))
    (src/'dir.rs').write_text(s)
    info=dict(source=sha(src/'dir.rs'),selection=sha(src/'selection.rs'))
    for step,cmd in [('binary',['build','--release','--bin','rg']),
                     ('tests',['test','-p','ignore','--lib'])]:
        start=time.monotonic()
        p=sp.run(['cargo',*cmd,'--locked','--offline','-j8'],cwd=source,env=env,capture_output=True,text=True)
        info[step+'_s']=time.monotonic()-start
        log=p.stdout+p.stderr
        (W/(k+'-'+step+'.log')).write_text(log)
        if p.returncode:
            info['failure']=step
            break
        assert 'Compiling ignore ' in log
        if step=='binary':
            exe=W/'bin'/k
            shutil.copyfile(source/'target/release/rg',exe)
            exe.chmod(0o755)
            info['sha']=sha(exe)
        else:
            info['passed']=int(re.search(r'test result: ok. (\d+) passed',log)[1])
    print(time.strftime('%T'),k,info.get('passed',info.get('failure')),flush=True)
    return info
if __name__=='__main__':
    setup()
    controls={}
    for t in ['covered','relaxed']:
        for label,s in [('ref',reference()),('carry',shortcut(reference())),('fix',repaired(t))]:
            k=t+'-'+label
            controls[k]=build(t,k,s)
            assert 'failure' not in controls[k],k
    save(D/'controls.json',controls)
