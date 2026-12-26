"""Check each linked worker and measure whole-call warm batches, E33."""
import argparse
import csv
import gzip
import hashlib
import json
import os
from pathlib import Path
import platform
import random
import resource
import select
from statistics import median
import subprocess as sp
import time

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[2] / '.lake/e33'
EXE = WORK / 'native/caller'
COMPACT = ('mixed','sparse','dense','clustered','short')
CLASSES = dict(B=('random','short','aligned','repeated','five'), C=COMPACT, D=COMPACT,
               T=('short','tail','stream'))
PADS = [0,32]
SEEDS = list(range(330031,330036))
ROUNDS = 7


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cpu():
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime + r.ru_stime


def busy(sib):
    line = next(s for s in Path('/proc/stat').read_text().splitlines()
                if s.startswith(f'cpu{sib} '))
    ticks = list(map(int,line.split()[1:9]))
    return sum(ticks) - sum(ticks[3:5])


def test(task,path,seeds=()):
    t, c = time.monotonic(), cpu()
    if not path.is_file():
        return dict(status='missing')
    row = dict(sha256=sha(path))
    sym = sp.check_output(['nm','-D',path],text=True)
    row['symbols'] = sym
    if [line.split()[-2:] for line in sym.splitlines()] != [['T','work']]:
        row['status'] = 'symbols'
    else:
        try:
            p = sp.run([EXE,'test',task,'_',path,*map(str,seeds)],capture_output=True,text=True,timeout=10)
            row.update(status=p.returncode,error=p.stderr)
            if not p.returncode:
                row['calls'], row['stack_changed_bytes'] = map(int,p.stdout.split())
        except sp.TimeoutExpired:
            row['status'] = 'timeout'
    row.update(seconds=time.monotonic()-t,cpu=cpu()-c)
    return row


def recv(proc):
    if not select.select([proc.stdout],[],[],20)[0]:
        proc.kill()
        raise TimeoutError()
    line = proc.stdout.readline()
    if not line:
        raise RuntimeError(proc.wait())
    return line.split()


def measure(task,paths,seed,pad,sib):
    t, c = time.monotonic(), cpu()
    rng = random.Random(seed * 100 + pad)
    classes = {}
    with sp.Popen([EXE,'time',task,str(seed),*paths.values()],
                  stdin=sp.PIPE,stdout=sp.PIPE,text=True) as proc:
        addr = dict(zip(paths,recv(proc),strict=True))
        assert len(set(addr.values())) == len(paths)
        launch = time.monotonic()-t
        for cls in rng.sample(CLASSES[task],len(CLASSES[task])):
            print(CLASSES[task].index(cls),file=proc.stdin,flush=True)
            calls,m,*lengths = map(int,recv(proc))
            rows = []
            classes[cls] = dict(calls=calls,lengths=lengths,m=m,rows=rows)
            kept = 0
            prior = []
            for _ in range(4*ROUNDS):
                order = prior[::-1] if kept%2 else rng.sample(range(len(paths)),len(paths))
                tick = busy(sib)
                start = time.monotonic_ns()
                print(1,*order,file=proc.stdin,flush=True)
                times = list(map(int,recv(proc)))
                elapsed = time.monotonic_ns()-start
                ticks = busy(sib)-tick
                assert len(times)==len(order) and min(times)>0
                rows.append(dict(order=order,ns=times,elapsed_ns=elapsed,sibling_ticks=ticks))
                if ticks==0:
                    prior = order
                    kept += 1
                    if kept==ROUNDS:
                        break
            print(0,file=proc.stdin,flush=True)
            if kept<ROUNDS:
                print(task,seed,pad,cls,'incomplete',kept,flush=True)
        proc.stdin.close()
        assert not proc.wait(timeout=5)
    return dict(seed=seed,pad=pad,keys=list(paths),address=addr,classes=classes,
                seconds=time.monotonic()-t,cpu=cpu()-c,launch=launch)


def write_csv(path,rows):
    with path.open('w') as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def summarize(data,dest):
    by_key = {}
    detail = []
    for task, group in data['tasks'].items():
        base = group['ref']
        positions = {}
        for block in group['timing']:
            keys,pad,seed = block['keys'],block['pad'],block['seed']
            for key,addr in block['address'].items():
                positions.setdefault(key,{}).setdefault(pad,set()).add(int(addr,16)%4096)
            for cls,info in block['classes'].items():
                rounds = [dict(zip(row['order'],row['ns'],strict=True))
                          for row in info['rows'] if not row['sibling_ticks']]
                for i,key in enumerate(keys):
                    rows = by_key.setdefault(key,{})
                    cell = rows.setdefault(f'{pad}/{cls}',[])
                    ratios = [r[i]/r[keys.index(base)] for r in rounds]
                    times = [r[i]/info['calls'] for r in rounds]
                    if len(rounds)==ROUNDS:
                        cell.append(median(ratios))
                    detail.append(dict(key=key,ref=base,pad=pad,seed=seed,workload=cls,n=len(rounds),
                        ns=median(times) if times else '',ratio=median(ratios) if ratios else '',
                        ratio_mad=median(abs(r-median(ratios)) for r in ratios) if ratios else ''))
        group['shifted'] = {k:len(p.get(0,[]))==len(p.get(32,[]))==1 and
              (next(iter(p[32]))-next(iter(p[0])))%64==32 for k,p in positions.items()}
    results = []
    cells = []
    for item in data['manifest']:
        k,task = item['key'],item['task']
        group = data['tasks'][task]
        checked = all(r['status']==0 for r in group['tests'][k].values())
        placed = group['shifted'].get(k,False)
        slow = unclear = 0
        worst,worst_cell = 0,''
        for name,ratios in by_key.get(k,{}).items():
            good = sum(r<=1.05 for r in ratios)
            status = 'pass' if good>=4 else 'slow' if len(ratios)-good>=4 else 'unresolved'
            slow += status=='slow'
            unclear += status=='unresolved'
            if ratios and median(ratios)>worst:
                worst,worst_cell = median(ratios),name
            cells.append(dict(key=k,cell=name,n=len(ratios),within=good,verdict=status,
                              ratio=median(ratios) if ratios else ''))
        complete = len(by_key.get(k,{}))==len(CLASSES[task])*len(PADS)
        verdict = ('check_failed' if not checked else 'incomplete' if not complete else
                   'placement' if not placed else 'pilot' if len(data['seeds'])==1 else
                   'slow' if slow else 'unresolved' if unclear else 'pass')
        results.append(dict(key=k,task=task,ref=item['ref'],checked=int(checked),
                qualified=int(verdict=='pass'),worst=worst or '',verdict=verdict,
                worst_cell=worst_cell,slow=slow,unresolved=unclear,shifted=int(placed)))
    write_csv(dest/'results.csv',results)
    if cells:
        write_csv(dest/'cells.csv',cells)
        write_csv(dest/'seeds.csv',detail)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('manifest',type=Path)
    ap.add_argument('dest',type=Path)
    ap.add_argument('--parallel',action='store_true')
    ap.add_argument('--pilot',action='store_true')
    ap.add_argument('--cpu',type=int,default=7)
    args = ap.parse_args()
    dest=args.dest
    dest.mkdir(parents=True,exist_ok=True)
    if args.manifest.suffix=='.gz':
        with gzip.open(args.manifest,'rt') as f:
            summarize(json.load(f),dest)
        return
    raw = dest/'raw.json.gz'
    if raw.exists():
        ap.error(f'{raw} exists, choose a fresh destination')
    start = time.time()
    os.sched_setaffinity(0,{args.cpu})
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    path = Path(f'/sys/devices/system/cpu/cpu{args.cpu}/topology/thread_siblings_list')
    sib, = set(map(int,path.read_text().split(',')))-{args.cpu}
    EXE.parent.mkdir(parents=True,exist_ok=True)
    flags = ['gcc','-O3','-march=x86-64-v3','-Wall','-Wextra','-Werror',
             'native.c','probe.S','-ldl','-o']
    t,c = time.monotonic(),cpu()
    sp.run([*flags,EXE],cwd=HERE,check=True)
    compile_time = dict(seconds=time.monotonic()-t,cpu=cpu()-c)
    manifest = json.loads(args.manifest.read_text())
    assert len(set(v['key'] for v in manifest))==len(manifest)
    seeds = [330009] if args.pilot else SEEDS
    data = dict(start=start,manifest=manifest,cpu=args.cpu,sibling=sib,hz=os.sysconf('SC_CLK_TCK'),
                model=next(s.split(': ')[1] for s in Path('/proc/cpuinfo').read_text()
                           .splitlines() if s.startswith('model name')),
                kernel=platform.release(),compiler=sp.getoutput('gcc --version').splitlines()[0],
                flags=flags,compile=compile_time,exe_sha256=sha(EXE),
                sources={f:sha(HERE/f) for f in ['native.c','probe.S','run.py']},
                seeds=seeds,rounds=ROUNDS,tasks={})
    def save():
        data.update(end=time.time(),children_cpu=cpu(),
                    child_peak_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
                    parent_cpu=time.process_time(),
                    parent_peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        tmp=dest/'pending.gz'
        with gzip.open(tmp,'wt',compresslevel=2) as f:
            json.dump(data,f,separators=(',',':'))
        tmp.replace(raw)
    for task in dict.fromkeys(m['task'] for m in manifest):
        keys = [v['key'] for v in manifest if v['task']==task]
        ref, = {v['ref'] for v in manifest if v['task']==task}
        group = data['tasks'][task] = dict(ref=ref,tests={},timing=[])
        def path(k,pad):
            return WORK/'build'/k/f'{pad}.so'
        print('checking',task,len(keys),flush=True)
        if args.parallel:
            from parallel import guards
            data['sources']['parallel.py']=sha(HERE/'parallel.py')
            group['tests'],group['guards']=guards(test,task,keys,path,PADS,seeds)
        else:
            for k in keys:
                group['tests'][k] = {str(p):test(task,path(k,p),seeds) for p in PADS}
        good = [k for k in keys if all(row['status']==0 for row in group['tests'][k].values())]
        print('failed',set(keys)-set(good),flush=True)
        save()
        if ref not in good:
            continue
        for seed in seeds:
            for pad in random.Random(seed).sample(PADS,len(PADS)):
                paths = {k:path(k,pad) for k in good}
                def unchanged():
                    return all(sha(p)==group['tests'][k][str(pad)]['sha256'] for k,p in paths.items())
                assert unchanged()
                block = measure(task,paths,seed,pad,sib)
                assert unchanged()
                group['timing'].append(block)
                print(task,seed,pad,round(block['seconds'],3),flush=True)
            save()
    summarize(data,dest)
    save()
    print('elapsed',data['end']-start,flush=True)


if __name__=='__main__':
    main()
