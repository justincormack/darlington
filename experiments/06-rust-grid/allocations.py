"""Measure allocation traffic outside the uninstrumented benchmark."""
from bench import HERE, P, run, wire, subprocess, verify


def sample():
    driver=(HERE/'src/main.rs').read_text()
    marker='    if count == "test" {'
    assert driver.count(marker)==1
    text=driver.replace(marker,'    if count == "probe" {return probe::<G>(c,wire);}\n'+marker)
    (P/'probe.rs').write_text(text+(HERE/'counters.rs').read_text())
    lib=HERE/'target/release'
    subprocess.run(['cargo','build','--locked','--release','--offline'],check=True,cwd=HERE)
    run.output('rustc','--edition=2024','-O',P/'probe.rs','--extern',
               f'activity_grid={lib}/libactivity_grid.rlib','-L',lib/'deps','-o',P/'alloc',cwd=HERE)
    rows=[]
    for mode in ['scan','distinct','mixed']:
        for caller in ['early','required','audit']:
            for variant in ['matched','native','seen','idiomatic']:
                for source in ['direct','checkpoint']:
                    for s in [1,16]:
                        cmd=[P/'alloc',variant,source,caller,'4095','8','0','probe']
                        result=subprocess.check_output(cmd,input=wire('4095',str(s),mode))
                        obs=list(map(int,result.split()))
                        assert obs[-1]==verify.reference(4095,s,mode,8,0,caller=='audit')
                        rows.append([variant,source,caller,mode,s,*obs])
    run.save('allocations','variant source caller mode stride requests bytes peak_live digest',rows)


if __name__=='__main__':
    sample()
