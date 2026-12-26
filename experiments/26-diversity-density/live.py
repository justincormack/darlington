from common import *
import lab
BASE={'lookup':'sorted','pipeline':'fused'}
def seed_src(t,f,author=0):
    if author:return read(DATA/f'seeds-{t}.json.gz')['watched'][f+'.rs']
    return (ROOT/t/(f+'.rs')).read_text()

def jobs(phase):
    if phase=='match':
        seq=[(t,f,i) for t in TASKS for f in FAMILIES[t] for i in (range(1,3) if f==BASE[t] else [1])]
    elif phase=='discovery':
        seq=[(t,'discover',b) for t in TASKS for b in range(1,4)]
    else:seq=[(t,a,b) for b in range(1,4) for t in TASKS for a in phase.split(',')]
    random.Random(2601).shuffle(seq)
    return seq

def prompt(t,arm,limit):
    info=f"""Independent timed safe Rust 2021 optimisation study. Work only inside this temporary folder. No outside sources, network, delegation, unsafe, test-specific shortcuts, persistent state, proc macros or threads. Do not edit supplied tools or harness. Read task.txt. You have {limit} seconds from launch INCLUDING tool calls. Check python3 -c 'import time;print(time.monotonic()-float(open("origin").read()))'. Submit early. Edit a NEW .rs file per strategy using the required API. Mandatory python3 lab.py NAME.rs after edits. The command writes candidate.rs (overwritten each time), compiles, checks edges, times public workloads and records source. Lower geometric mean ns over classes 0–3 wins. Output includes index creation, all query calls, allocations and destruction. All public O3 trials by deadline are automatically considered, including supplied baseline. A second argument 0,1,2 is for optional cheaper diagnostic builds only. Only successful recorded O3 submissions count. Read bench.rs for public distribution. Keep every legal input correct. Finish before timeout.\n"""
    if arm in FAMILIES[t]:
        return info+'Local refinement only. Optimise start.rs keeping its family: '+FAMILIES[t][arm]+'. Keep internal layout strategy, materialisation, ordering, traversal count, conditional versus unconditional scatter. No switching or replacing algorithms. You can tune loops, chunks, hash implementation, preallocation, K, ALT, inlining, etc. Record each attempt. No need to use all time.'
    if arm=='discover':
        return info+"""Discover a diverse portfolio. start.rs is the baseline labelled """+BASE[t]+""". Aim for three to five distinct strategies total. Name each new file after its structural strategy and record with lab.py. One complete candidate per strategy, first successful submission per strategy retained. Different traversal, data structure or materialisation is structural. Varying parameters alone is not. Include useful local knobs if possible (optional): const K: usize = 4; and const ALT: bool = false; on separate lines. They must work for K=1,2,4,8 and both ALT values. No prior winners supplied. Submit as you go."""
    if arm=='A':return info+'Unrestricted. Aim for the fastest correct source. Explore any algorithms or changes and create your own automation on the clock if useful. Baseline in start.rs.'
    info+='Optional python3 tune.py NAME.rs tests local K/ALT and inline settings automatically. Only run on correct parameterised sources supporting K=1,2,4,8 and both ALT values, or sources without these constants.\n'
    if arm=='X':return info+"""Unrestricted adaptive hybrid. Decide when to discover strategies, screen by compiler levels, use automatic tuning or refine by hand. Record the next action, evidence, alternatives and reason in decisions.txt BEFORE each new result including when to stop. Baseline in start.rs."""
    info+='Same frozen portfolio with timings in portfolio.json. Look at these files. Improve the best public score. Starting candidates remain eligible. '
    if arm=='local':
        return info+'Local only: stay within supplied strategies, no changes to algorithm, number of passes, index design, conditional vs unconditional scatter or mixing between strategies. Keep a note of parent file in decisions.txt.'
    return info+'Open exploration: same tools, permitted to leave the portfolio, invent algorithms or adapt existing ones. Note parent or new strategy in decisions.txt.'

def launch(job,cpu):
    t,arm,b=job
    key=f'{t}-{arm}-{b}'
    dest=DATA/'live'/(key+'.json.gz')
    if dest.exists():return
    limit=90 if arm=='discover' else 170 if arm in ['A','X'] else 80
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        harness(d,t)
        (d/'seed').write_text(str(37 if arm in FAMILIES[t] else 101+b))
        shutil.copy(ROOT/'lab.py',d)
        if arm in ['X','local','open']:shutil.copy(ROOT/'tune.py',d)
        if arm in ['local','open']:
            portfolio=read(DATA/'portfolios.json.gz')[f'{t}-{b}']
            write(d/'portfolio.json',{p['file']:p['score'] for p in portfolio})
            for p in portfolio:(d/p['file']).write_text(p['src'])
        else:(d/'start.rs').write_text(seed_src(t,arm if arm in FAMILIES[t] else BASE[t]))
        msg=prompt(t,arm,limit)
        rec=session(d,key,msg,cpu,limit,['decisions.txt'])
        rec.update(task=t,arm=arm,block=b,attempts=[])
        log=d/'attempts'
        if log.exists():
            for l in log.read_text().splitlines():
                try:rec['attempts'].append(json.loads(l))
                except ValueError:rec['partial']=True
        write(dest,rec)
        print(key,rec['status'],round(rec['elapsed']),len(rec['attempts']),sum('run' in a for a in rec['attempts']),rec['changed'],flush=True)
        if not rec['thread'] or rec['status'] not in [0,-9]:raise RuntimeError(key)
def getlive(t,a,b):return read(DATA/'live'/f'{t}-{a}-{b}.json.gz')
def valid(r,deadline):
    return [(j,a) for j,a in enumerate(r['attempts']) if 'run' in a and a['opt']==3 and a['end']<=r['start']/1e9+deadline]
if __name__=='__main__':
    for phase in sys.argv[1:]:distribute(jobs(phase),launch)
