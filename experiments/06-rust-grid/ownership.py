"""Check the retained-original result under alternative allocator settings."""
import os
from bench import RUST, run, wire, random, subprocess, median, defaultdict, verify


def main():
    jobs=[(name,setting) for name in ('seen','idiomatic') for setting in
          ('default','MALLOC_MMAP_THRESHOLD_','MALLOC_TRIM_THRESHOLD_')]
    samples=defaultdict(list)
    rng=random.Random(6004)
    rows=[]
    data=wire('4095','16','scan')
    for r in range(14):
        rng.shuffle(jobs)
        for name,setting in jobs:
            env=os.environ.copy()
            assert not any(k.startswith('MALLOC_') for k in env)
            if setting!='default':
                env[setting]='2097152'
            cmd=[RUST,name,'direct','required','4095','8','0','4']
            values=list(map(int,subprocess.check_output(cmd,input=data,env=env).split()))
            assert values[-1]==(4*verify.reference(4095,16,'scan',8,0,False))&verify.MAX
            samples[name,setting].append(values[0]/4)
            rows.append([r,name,setting,*values])
    run.save('ownership','round variant setting total setup update report query archive release digest',rows)
    ratios=[]
    for setting in sorted({s for _,s in jobs}):
        a,b=[samples[k,setting][5:] for k in ('idiomatic','seen')]
        ratios.append([setting,median(a),median(b),*run.ratio(a,b)])
    run.save('ownership-summary','setting owned_ns shared_ns ratio lo hi',ratios)


if __name__=='__main__':
    main()
