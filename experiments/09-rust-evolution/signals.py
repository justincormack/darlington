"""Pinned x86-64 service checks. Unrecognised code needs review."""
from collections import defaultdict
import re
from statistics import median
import subprocess
import sys

from compile_grid import WORK, bench, binary, output, sha
from study import expected, jobs, labels, packets
from rank import read


def functions(exe):
    asm = output('objdump','-Cd','--no-show-raw-insn',exe)
    return dict(re.findall(r'^[a-f0-9]+ <(.+)>:\n([\s\S]*?)\n\n',asm,re.M))


def inspect_one(stage,label):
    out = WORK/(stage+'-ir')/label
    exe = binary(stage,label)
    v = label.split('-')[0]
    asm = functions(exe)
    ir = dict(re.findall(r'^; (.+)\n(?:; Function Attrs: .*\n)?(define .*?\n[\s\S]*?^})',
                         (out/'grid.ll').read_text(),re.M))
    mir = (out/'grid.mir').read_text()
    kind = 'borrowed::Borrowed' if v=='borrowed' else 'idiomatic::Owned'
    method = f'<activity_grid::{kind} as activity_grid::Grid>::'
    decoder = method+'decode' if v=='borrowed' else 'activity_grid::decode'
    apply = method+'apply'
    query = 'activity_grid::rectangles'
    dec = asm.get(decoder,'')
    calls = [s.strip() for s in dec.splitlines() if re.search(r'\b(call|jmp)\s',s)
             and ('+' not in s.split('<')[-1] or '*' in s)]
    growth = any(re.search('raw_vec|__rust_alloc|Vec<usize>',s) for s in calls)
    # A leaf or only memcpy. More complex shapes get no absence claim.
    leaf = dec and all('<memcpy@' in s for s in calls)
    status = 'review' if not leaf else 'leaf-or-copy'
    if growth:
        status = 'growth'
    if stage=='a' and label in ['borrowed-release','borrowed-release-iterator']:
        assert status=='leaf-or-copy' and decoder in ir
    if stage=='a' and label in ['idiomatic-release','borrowed-release-collect']:
        assert status!='leaf-or-copy'
    # Preserve A's classification even if a new caller bypasses the entry point.
    receive = asm.get(method+'receive','')
    rect = asm.get(query,'')
    vector = rect.count('paddq')
    if stage=='a' and label in ['borrowed-release','idiomatic-release']:
        assert vector and 'vector.reduce.add' in ir[query]
    if stage=='a' and label=='borrowed-1':
        assert rect and not vector
    if v=='borrowed':
        assert 'fn positions(' in mir
    return [label,sha(exe),status,len(calls),bool(rect),vector,
            ir.get(query,'').count('vector.reduce.add'),bool(asm.get(apply)),
            len(re.findall('load i32, .*align 1,',ir.get(apply,''))),
            ir.get(apply,'').count('panic_bounds_check'),
            sum('::once::' in k and 'activity_grid' in k for k in asm),
            sum('try_fold' in k and 'borrowed::positions' in k for k in asm),
            bool(receive),receive.count('call')]


def analyse(stage):
    names = labels('code') if stage=='a' else labels('b')
    samples = list(jobs('code' if stage=='a' else 'split'))
    signals,alloc = [],[]
    hashes = {r['label']:r for r in read(stage+'-emit')}
    for label in names:
        row = inspect_one(stage,label)
        signals.append(row)
        assert row[1]==hashes[label]['timed_sha']
        probe = WORK/(stage+'-ir')/label/'probe'
        assert sha(probe)==hashes[label]['probe_sha']
        for k in samples:
            caller,w,s,mode,q,left,split = k
            cmd = [probe,label.split('-')[0],'direct',caller,str(w),str(q),str(left),'probe']
            obs = list(map(int,subprocess.check_output(cmd,input=packets(w,s,mode,split)).split()))
            assert obs[-1]==expected(k)
            alloc.append([label,w,s,mode,split,*obs])
    bench.run.save(stage+'-signals','label sha decoder transfers query_found paddq ir_vector apply_found ir_i32_align1 ir_bounds once_symbols try_fold_symbols receive_found receive_calls',signals)
    bench.run.save(stage+'-alloc','label width stride mode split requests bytes peak digest',alloc)
    if stage=='a':
        # Differential allocation check on dense and sparse traffic at equal width.
        cost = {(v,s):(n,b) for v,w,s,m,_,n,b,*_ in alloc if w==4095 and m=='distinct'}
        for v in names:
            if v.startswith('borrowed') and not v.endswith('collect'):
                assert cost[v,1]==cost[v,16]
            else:
                assert cost[v,1][1]>cost[v,16][1]
        query = defaultdict(list)
        for r in read('placement'):
            if int(r['round'])>=5:
                query[r['exe'],r['width'],int(r['first_paddq'])%64].append(int(r['query'])/int(r['reps']))
        for k,ns in sorted(query.items()):
            print(*k,round(median(ns)/1000,1))


if __name__=='__main__':
    analyse(sys.argv[1])
