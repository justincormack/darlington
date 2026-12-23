"""Matched edits to an application of the stride proof."""
import random
import subprocess
from selectbench import HERE, WORK, init, save, body, median, shutil
from build import timed, LEAN

def case(kind,edit):
    s = 8 if edit=='stride' else 16
    n = '(xs.size - 1)' if edit=='boundary' else 'xs.size'
    caller = 'required' if edit=='caller' else 'early'
    schedule = f"List.range' 0 (({n} + {s-1}) / {s}) {s}"
    if edit=='duplicate':
        schedule = '0 :: 0 :: '+schedule
    if kind=='direct':
        return body(schedule,'current xs is',caller).replace('import Static\n','')
    if kind=='local':
        proof = f'''by
    refine ⟨List.nodup_range' {s} (by decide), ?_⟩
    intro j hj
    obtain ⟨i, hi, rfl⟩ := List.mem_range'.mp hj
    omega'''
    else:
        proof = f'validRange xs.size {s} (by decide)'
        if edit=='boundary':
            proof = f'''by
    have h := validRange {n} {s} (by decide)
    exact ⟨h.1, fun j hj => Nat.lt_of_lt_of_le (h.2 j hj) (Nat.sub_le _ _)⟩'''
    imports = 'import Sparse.Range\n' if kind=='reuse' else ''
    return imports+body(schedule,f'proven xs is ({proof})',caller)


def main():
    rng = random.Random(184)
    rows = []
    kinds = ['direct','local','reuse']
    for r in range(5):
        rng.shuffle(kinds)
        for kind in kinds:
            p = WORK/'cost'/kind
            init(p)
            shutil.copy(HERE/'Range.lean',p/'Sparse')
            b = p/'.lake/build'
            if b.exists():
                shutil.rmtree(b)
            for edit in ['clean','cached','check','stride','boundary','caller']:
                src = case(kind,edit)
                if edit not in ['cached','check']:
                    (p/'Policy.lean').write_text(src)
                cmd = ['lake','build']
                if edit=='check':
                    cmd = [LEAN,'Policy.lean','--setup',b/'ir/Policy.setup.json']
                obs = timed(cmd,p,p/'time.log')
                rows.append([r,kind,edit,len(src.splitlines()),len(src),*obs])
            if kind!='direct':
                (p/'Invalid.lean').write_text(case(kind,'duplicate'))
                bad = subprocess.run(['lake','env','lean','Invalid.lean'],cwd=p,
                                     stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
                assert bad.returncode and 'error' in bad.stdout
                (p/'invalid.log').write_text(bad.stdout)
    save('proof.csv','round kind edit lines bytes wall_ns cpu_ns rss_kib',rows)
    for kind in sorted(kinds):
        print(kind,[round(median(a[5] for a in rows if a[1:3]==[kind,e])/1e6)
                    for e in ['clean','cached','check','stride','boundary','caller']])

if __name__=='__main__':
    main()
