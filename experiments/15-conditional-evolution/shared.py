"""Reuse the pinned 14 CLI, source identities, Cargo log parser and gate."""
import os,sys
from pathlib import Path
E=Path(__file__).resolve().parent
D=E/'data'
W=Path(os.environ.setdefault('W',str(E.parents[1]/'.lake/rust15'))).resolve()
sys.path.insert(1,str(E.parent/'14-software-evolution'))
import common,ledger,replay,builds,fixtures
from common import ENV,digest,sha,dump,load,run,random,shutil,sp,time,json,st
from replay import git,files,identity,sync,export,gate,fetch,apply
from ledger import table
for module in [common,ledger,replay,builds,fixtures]:
    module.E=E
    module.D=D
def manifest():
    p=W/'order'
    assert sha(p)==(D/'history.sha').read_text().split()[0]
    seq=p.read_text().splitlines()
    assert len(seq)==31
    return seq
PATH='crates/ignore/src/dir.rs'
