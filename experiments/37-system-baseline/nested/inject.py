"""Capture immutable pages only during the point workload. Replay before dropping DB."""
from pathlib import Path
import sys

d=Path(sys.argv[1])
src=d/'redb/src'
f=src/'tree_store/btree.rs'
s=f.read_text()
marker='let child_page = match page.memory()[0] {'
i=s.index(marker,s.index('fn get_helper(&self, page: &PageImpl, query:'))
f.write_text(s[:i]+'if std::any::type_name::<K>() == "u64" && std::any::type_name::<V>() == "&[u8]" { record37(page, query); }\n            '+s[i:]+'\n'+Path(__file__).with_name('trace.rs').read_text())
for f,path in [(src/'tree_store/mod.rs','btree'),(src/'lib.rs','tree_store')]:
    with f.open('a') as out:
        print('\npub use '+path+'::{start37, replay37};',file=out)
f=d/'src/main.rs'
s=f.read_text()
# Only capture while the table is open. Calls during begin_read/open_table can use other types.
s=s.replace('for _ in 0..32 {','for turn in 0..32 {').replace('for _ in 0..6000 {','if turn==0 {redb::start37();}\n                for _ in 0..6000 {')
s=s.replace('black_box(hash);','redb::replay37();\n    black_box(hash);')
f.write_text(s)
