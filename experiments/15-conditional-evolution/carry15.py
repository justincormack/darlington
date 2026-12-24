"""Would the preventive control survive a direct three-way merge? No benchmarking here."""
from preventive import precise
from ledger15 import *

def carry(out):
    rows=[]
    with tempfile.TemporaryDirectory() as t:
        root=Path(t)
        path=root/PATH
        path.parent.mkdir(parents=True)
        prev,edit,upstream=[root/x for x in ('base','ours','theirs')]
        for i,rev in enumerate(manifest()):
            incoming=git('show',rev+':'+PATH)
            upstream.write_bytes(incoming)
            path.write_bytes(incoming)
            precise(root)
            if i:
                merged=sp.run(['git','merge-file','-p',edit,prev,upstream],env=ENV,capture_output=True)
                assert 0<=merged.returncode<=127
                rows.append([i,rev,sha(prev),sha(edit),sha(upstream),sha(path),merged.returncode,
                             int(merged.stdout==path.read_bytes())])
            prev.write_bytes(incoming)
            edit.write_bytes(path.read_bytes())
    table(out,'carry','step rev base ours theirs reapplied conflicts same',rows)
if __name__=='__main__':carry(D)
