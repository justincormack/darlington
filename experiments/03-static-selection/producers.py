"""One caller obligation, representation and implementation per binary."""
import shlex
from selectbench import (HERE, WORK, init, body, compile_case, timings, samples, save,
                         output, median, interval, re, shutil, sys)
from bench import BIN, CLANG


def source(layout, caller, kernel):
    count = 'visits xs.size (step+1)'
    schedule = f"List.range' 0 ({count}) (step+1)"
    if layout == 'range':
        producer = count
        call = ('currentRange xs' if kernel=='current' else 'fromRange xs xs')+' 0 (step+1) is'
    else:
        producer = {'list':schedule,'repeat':f'0 :: {schedule}',
                    'mixed':f'let js := {schedule}\n            if seed % 2 == 0 then 0 :: js else js'}[layout]
        call = {'current':'proven xs is (validRange _ _ (Nat.succ_pos step))',
                'snapshot':'snapshot xs is','checked':'(checked xs is).get!'}[kernel]
    return 'import Sparse.Range\n'+body(producer,call,caller)


def probe(p, name):
    b = p/'.lake/build'
    args = shlex.split((b/'bin/trial.rsp').read_text())
    for mod in ['Core','Range']:
        src = b/f'ir/Sparse/{mod}.c'
        c,n = re.subn(r'(\w+ = lean_array_set\((\w+),)',
                      r'if (!lean_is_exclusive(\2)) printf("copy "); \1',src.read_text())
        assert n==2
        diag = b/f'{mod}Probe.c'
        diag.write_text('extern int printf(const char *, ...);\n'+c)
        obj = diag.with_suffix('.o')
        output(BIN/'leanc','-O3','-DNDEBUG','-DLEAN_EXPORTING','-c',diag,'-o',obj)
        args[args.index(str(src)+'.o.export')] = str(obj)
    output(CLANG,'-o',b/'probe',*args)
    for s in (1,5,16):
        copies = output(b/'probe','32768',str(s),'3').count('copy ')
        assert copies==(0 if name.endswith('early-current') else 6),(name,copies)
        yield [name,s,copies/6]


def run():
    p = WORK/'producer'
    init(p)
    shutil.copy(HERE/'Range.lean',p/'Sparse')
    main = p/'Main.lean'
    main.write_text(main.read_text().replace('step.toNat!', 'step.toNat! - 1'))
    names,control,events = [],[],[]
    for layout in ['list','range','repeat','mixed']:
        known = layout in ['list','range']
        for caller in (['early','retain','required'] if known else ['early']):
            for kernel in (['snapshot','current'] if known else ['snapshot','checked']):
                name = '-'.join([layout,caller,kernel])
                compile_case(p,name,source(layout,caller,kernel))
                if known:
                    events.extend(probe(p,name))
                    names.append(name)
                else:
                    control.append(name)
    save('copies.csv','path stride copies_per_call',events)
    timings(p,names,[1,5,16],'producers.csv')
    timings(p,control,[16],'duplicates.csv')


def analyse():
    runs = samples('producers.csv') | samples('duplicates.csv')
    rows,choices = [],[]
    for (k,n,s,scope),v in sorted(runs.items()):
        layout,caller,kernel = k.split('-')
        ref = runs[f'{layout}-{caller}-snapshot',n,s,scope]
        rows.append([k,n,s,scope,median(v),*interval(v,ref)])
    save('producers-summary.csv','path n stride scope ns ratio lo hi effect',rows)
    for layout in ['list','range','repeat','mixed']:
        known = layout in ['list','range']
        for caller in (['early','retain','required'] if known else ['early']):
            prefix = f'{layout}-{caller}-'
            def costs(kernel):
                return [runs[prefix+kernel,n,s,'total'] for n in (4096,32768)
                        for s in ([1,5,16] if known else [16])]
            ref = costs('snapshot')
            alt = costs('current' if known else 'checked')
            use = known and caller=='early'
            def mix(groups):
                return [sum(r)/len(groups) for r in zip(*groups)]
            a,b = mix(ref), mix(alt)
            best = sum(min(median(x),median(y)) for x,y in zip(ref,alt))/len(ref)
            def mean_time(groups):
                return sum(map(median,groups))/len(groups)
            x,y = mean_time(ref),mean_time(alt)
            selected = y if use else x
            choices.append([layout,caller,'current' if use else 'snapshot',x,y,
                            *interval(b,a),x-selected,selected-min(x,y),
                            selected-best])
    save('decisions.csv','layout caller choice ref_ns alt_ns ratio lo hi effect saved_ns excess_ns vs_oracle_ns',choices)


if __name__=='__main__':
    if '--analyse' not in sys.argv:
        run()
    analyse()
