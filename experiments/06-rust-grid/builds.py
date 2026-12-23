"""Comparable Cargo builds in fresh private copies of this package."""
import os
import shutil
import sys
import tempfile
from statistics import median
from corpus import HERE, DATA, P, run

run.DATA = DATA
P.mkdir(parents=True,exist_ok=True)


def builds(stage):
    rows = []
    for i in range(5):
        with tempfile.TemporaryDirectory(dir=P) as tmp:
            d = run.Path(tmp)
            for name in ['Cargo.toml','Cargo.lock','rust-toolchain.toml']:
                shutil.copy(HERE/name,d)
            shutil.copytree(HERE/'src',d/'src')
            if stage=='owned-only':
                # Remove only the experimental controls from this temporary build.
                lib=d/'src/lib.rs'
                lib.write_text(lib.read_text().replace('pub mod matched;',''))
                main=d/'src/main.rs'
                lines=main.read_text().splitlines(keepends=True)
                main.write_text(''.join(line for line in lines if not line.strip().startswith(
                    ('matched::{','"native" =>','"seen" =>','"matched" =>'))))
                assert main.read_text().count('=> bench::<')==1
            log = P/f'{stage}-cargo-{i}.log'
            log.write_text('')
            for action in ['clean','cached','edit']:
                if action=='edit':
                    f = d/'src/reduction.rs'
                    s = f.read_text()
                    old = 'words.iter().copied().fold(0, u64::wrapping_add)'
                    assert old in s
                    f.write_text(s.replace(old,'words.iter().fold(0u64, |a, &x| a.wrapping_add(x))'))
                cmd = ['cargo','build','-vv','--release','--offline','--locked']
                rows.append([i,action,*run.timed(cmd,d,log)])
            run.timed(['cargo','test','--release','--offline','--locked'],d,log)
    run.save(stage+'-cargo','round action wall_ns cpu_ns rss_kib',rows)
    print(stage,[(a,round(median(x[2] for x in rows if x[1]==a)/1e6,1))
                 for a in ['clean','cached','edit']])


if __name__=='__main__':
    assert not os.environ.get('CARGO_TARGET_DIR')
    builds(sys.argv[1])
