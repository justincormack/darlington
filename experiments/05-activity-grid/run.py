"""Generate two monomorphic Lean services in an isolated Lake project."""
import csv
import random
import re
import shlex
import shutil
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median, mean

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from build import BIN, CLANG, machine, output, timed

P = ROOT/'.lake/activity'
DATA = HERE/'data'
BOX = ['Values','a[i]!','a.set! i v','''Id.run do
  let mut h : UInt64 := 0
  for j in [:len] do h := h + a[i+j]!
  return h''','boxed (c.rows*c.w)']
PACKED = ['Words','readAt a i.toUSize','writeAt a i.toUSize v','wordSum a i.toUSize len.toUSize','packed c']


def layout(name,args):
    text = (HERE/'Layout.lean.in').read_text()
    for key,v in zip('NAME TYPE READ WRITE SUM PREPARE'.split(),[name,*args],strict=True):
        text = text.replace(key,v)
    return text


def save(name,header,rows):
    with (DATA/(name+'.csv')).open('w') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)


def build(stage):
    P.mkdir(parents=True,exist_ok=True)
    shutil.copytree(HERE.parent/'02-property-driven-updates/Sparse',P/'Sparse',dirs_exist_ok=True)
    shutil.copy(HERE.parent/'03-static-selection/Range.lean',P/'Sparse')
    shutil.copy(HERE.parent/'04-efficient-primitives/Slices.lean',P)
    for f in ['History.lean','Rectangles.lean','lakefile.toml','Grid.lean','Reports.lean','words.c']:
        shutil.copy(HERE/f,P)
    shutil.copy(HERE.parent/'04-efficient-primitives/reduce.c',P)
    src = layout('Box',BOX)+'\n'+layout('Packed',PACKED)
    (P/'Main.lean').write_text((HERE/'Main.lean.in').read_text().replace('LAYOUTS',src))
    b = P/'.lake/build'
    log = P/'build.log'
    costs = []
    cc = [BIN/'leanc','-O3','-DNDEBUG','-DLEAN_EXPORTING','-fno-lto','-c']
    for f in ['words','reduce']:
        costs.append([f,*timed([*cc,f+'.c','-o',f+'.o'],P,log)])
    # Lake's moreLinkArgs does not track the contents of the C objects.
    (b/'bin/service').unlink(missing_ok=True)
    for label in ['build']+['cached']*5:
        costs.append([label,*timed(['lake','build'],P,log)])
    save(stage+'-build','action wall_ns cpu_ns rss_kib',costs)
    (P/'Main.ir').write_text(output('lake','env','lean','-Dtrace.compiler.ir.result=true','Main.lean',cwd=P))
    exe = b/'bin/service'
    for fn in ['general','aligned','grid_sum']:
        asm = output('objdump','--no-show-raw-insn','--disassemble='+fn,exe)
        assert '<'+fn+'>:' in asm
        (P/(fn+'.asm')).write_text(asm)
    src = b/'ir/Main.c'
    diag,n = re.subn(r'(\w+ = lean_array_set\((\w+),)',
        r'if (!lean_is_exclusive(\2)) printf("copy "); \1',src.read_text())
    assert n
    (P/'probe.c').write_text('extern int printf(const char *, ...);\n'+diag)
    args = shlex.split((b/'bin/service.rsp').read_text())
    for f,old in [('probe',str(src)+'.o.export'),('words','words.o')]:
        obj = f+'-probe.o'
        output(*cc,'-DPROBE',f+'.c','-o',obj,cwd=P)
        args[args.index(old)] = obj
    output(CLANG,'-o','probe',*args,cwd=P)
    return exe


LAYOUTS = ['box','tight','pad','packTight','packPad']
DEV = [(w,s) for w in (512,4095) for s in (1,16)]
KEYS = 'layout kind caller width stride mode queries left'
SCOPES = ['total','setup','update','report','query','archive','release']


HELD = [(1023,7,3),(2048,3,5),(3073,11,2)]
STAGES = ['baseline','external','queries','audit','replay','held-scan','held-mixed']


def jobs(stage):
    external = stage in ['external','replay','held-mixed']
    audit = stage=='audit' or stage.startswith('held')
    modes = ['distinct','mixed'] if external else ['scan']
    if stage.startswith('held'):
        work = HELD
        modes = [stage.split('-')[1]]
    else:
        work = [(w,s,q) for w,s in DEV for q in ([1,8] if stage in ['queries','audit'] else [0])]
    for layout in LAYOUTS:
        for kind in ['snapshot','checked' if external else 'current']:
            for caller in ['early','audit' if audit else 'required']:
                for w,s,q in work:
                    for mode in modes:
                        for left in ([0,1] if q else [0]):
                            yield (layout,kind,caller,str(w),str(s),mode,str(q),str(left))


def run(stage):
    exe = build(stage)
    if not (DATA/'machine.txt').exists():
        (DATA/'machine.txt').write_text(machine().rstrip()+'\n')
    cases = list(jobs(stage))
    tests = set(cases)
    for key in cases:
        for w,s in [(1,1),(7,0),(17,16)]:
            tests.add((*key[:3],str(w),str(s),*key[5:]))
    tests.update(jobs('baseline'))
    if stage in ('audit','queries'):
        tests.update((*key[:6],'8','1') for key in jobs('external') if key[3]=='512')
    for key in sorted(tests):
        assert output(exe,*key,'test').strip()=='pass',key
    print(len(tests),'differential streams passed',flush=True)
    checks,events = {},[]
    for key in cases:
        layout,kind,caller,w,s,mode,q,left = key
        obs = output(P/'probe',*key,'0').split()
        copies = obs.count('copy')
        expected = 4 if mode=='mixed' else 6
        if kind!='snapshot' and caller!='required':
            expected = (2 if mode=='mixed' else 0) + (2 if caller=='audit' else 0)
        assert copies==expected,(key,copies)
        bases = [x[4:] for x in obs if x.startswith('base')]
        if layout in ('pad','packPad'):
            assert all(b=='0' for b in bases)
        hits = [int(x[3:]) for x in obs if x.startswith('hit')]
        misses = [int(x[4:]) for x in obs if x.startswith('miss')]
        pitch = int(w)+(int(w)%2 if layout in ('pad','packPad') else 0)
        counts = [0]*8
        for i in hits+misses:
            counts[i//pitch] += 1
        if layout!='box':
            expected = [8 if caller=='audit' else 6]*8
            for t in range(6):
                for j in range(int(q)):
                    for r in range(6):
                        expected[(t+j)%3+r] += 1
            assert counts==expected,(key,counts)
            if layout in ('pad','packPad'):
                assert len(misses)==int(left)*36*int(q)
        events.append([*key,copies,len(hits),len(misses),' '.join(bases),' '.join(map(str,counts))])
        assert checks.setdefault((caller=='audit',*key[3:]),int(obs[-1]))==int(obs[-1])
    save(stage+'-probe',KEYS+' copies aligned general residues row_visits',events)
    def ticks():
        return {line.split()[0]:list(map(int,line.split()[1:9])) for line in Path("/proc/stat").read_text().splitlines() if line.startswith("cpu")}
    before = ticks()
    rng = random.Random(537)
    rows = []
    for r in range(14):
        rng.shuffle(cases)
        for key in cases:
            w,s,mode = key[3:6]
            reps = 12 if int(w)<1500 else 4
            v = list(map(int,output(exe,*key,str(reps)).split()))
            assert v[-1]==reps*checks[key[2]=='audit',*key[3:]] % (1<<64),(key,v)
            rows.append([*key,r,reps,*v])
    cpu = []
    for core,end in ticks().items():
        delta = [a-b for a,b in zip(end,before[core])]
        cpu.append([core,sum(delta),delta[3],1-delta[3]/sum(delta)])
    save(stage+'-cpu','core ticks idle busy',cpu)
    save(stage,KEYS+' round reps '+' '.join(SCOPES)+' checksum',rows)


def ratio(x,y):
    q = sorted(a/b for a,b in zip(x,y,strict=True))
    assert len(q)==9
    return q[4],q[1],q[7]


def analyse(stage):
    runs = defaultdict(list)
    with (DATA/(stage+'.csv')).open() as f:
        reader = csv.DictReader(f)
        # Earlier commits had fewer dimensions and clock boundaries.
        fields = reader.fieldnames
        dims = fields[:fields.index('round')]
        scopes = fields[fields.index('reps')+1:-1]
        for d in reader:
            key = tuple(d[k] for k in dims)
            assert int(d['round'])==len(runs[key,'total'])
            for scope in scopes:
                runs[key,scope].append(int(d[scope])/int(d['reps']))
    cases = [case[:len(dims)] for case in jobs(stage)]
    assert len(runs)==len(cases)*len(scopes)
    rows = []
    for k in cases:
        stats = [median(runs[k,scope][5:]) for scope in scopes]
        base = ('box','snapshot',*k[2:])
        rows.append([*k,*stats,*ratio(runs[k,'total'][5:],runs[base,'total'][5:])])
    save(stage+'-summary',' '.join(dims+scopes)+' vs_box_snapshot lo hi',rows)
    for_mix = defaultdict(dict)
    for key in cases:
        layout,kind,caller,*cell = key
        for source in ['direct','checkpoint']:
            if layout!='box' and layout.startswith('pack')!=(source=='checkpoint'):
                continue
            group = for_mix[source,caller]
            group.setdefault((layout,kind),[]).append(runs[key,'total'][5:])
    choices,means,comparisons = [],[],[]
    for (source,caller),group in for_mix.items():
        times = {k:mean(map(median,v)) for k,v in group.items()}
        best = min(times,key=times.get)
        chosen = ('pad' if source=='direct' else 'packPad','current' if caller=='early' and stage!='external' else 'snapshot')
        if stage in ['audit','replay','held-scan','held-mixed']:
            chosen = ('tight' if source=='direct' else 'packTight',
                      'snapshot' if stage in ('held-mixed','replay') else 'current')
        def mix(k):
            return [mean(samples) for samples in zip(*group[k],strict=True)]
        ref = ('box','snapshot')
        for k,x in times.items():
            means.append([source,caller,*k,x,*ratio(mix(k),mix(ref))])
            if stage.startswith('held') and k!=chosen:
                comparisons.append([stage,source,caller,*chosen,*k,*ratio(mix(chosen),mix(k))])
        choices.append([source,caller,*chosen,*best,times[ref],times[chosen],times[best],
                        times[chosen]-times[best],*ratio(mix(chosen),mix(best))])
    if comparisons:
        save(stage+'-paired','stage source caller layout kernel other_layout other_kernel ratio lo hi',comparisons)
    save(stage+'-mix','source caller layout kind ns vs_ref lo hi',means)
    save(stage+'-decisions','source caller layout kind best_layout best_kind ref_ns chosen_ns best_ns excess_ns ratio lo hi',choices)


if __name__=='__main__':
    stage = sys.argv[1]
    if stage not in STAGES:
        raise SystemExit('expected one of '+', '.join(STAGES))
    if '--analyse' not in sys.argv:
        run(stage)
    analyse(stage)
