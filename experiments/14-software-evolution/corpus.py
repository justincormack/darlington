"""Construct all partitions before discovery. Publish the reserve manifest after freezing."""
from common import *
import tarfile
source='https://codeload.github.com/golang/go/tar.gz/refs/tags/go1.22.1'
f=W/'go.tgz'
if not f.exists():run('curl','-fsSL','--retry','2',source,'-o',f)
assert sha(f)=='e6dbc2e591b577ef7d3cb0f6572568521c2dcfe8c7521f1253fe23fd624cdc56'
groups=['train','dev','reserve']
words=[('io.Reader','func (New|Test)','return ','package main'),
       ('context.Context','func (Benchmark|Example)','if ','package runtime'),
       ('bytes.Buffer','func (Fuzz|new)',' //','package net')]
seen=set()
data={g:dict(files={},queries=[['-Fn',a],['-F','DarlingtonMissing'+g],['-c',b],
        ['-IN','-F',c],['-Fn','-g','*.go',d]]) for g,(a,b,c,d) in zip(groups,words)}
with tarfile.open(f) as tar:
    for m in tar:
        if not (m.isfile() and m.name.startswith('go-go1.22.1/src/') and m.name.endswith('.go') and 0<m.size<120000):continue
        name=m.name.split('/',1)[1]
        assert '..' not in Path(name).parts
        raw=tar.extractfile(m).read()
        h=digest(raw)
        if h in seen:continue
        seen.add(h)
        g=groups[int(digest(('14/'+name).encode()),16)%3]
        dst=W/g/name
        dst.parent.mkdir(parents=True,exist_ok=True)
        dst.write_bytes(raw)
        data[g]['files'][name]=h
for g in groups:
    (W/g/'src/.ignore').write_text('testdata/\n*_test.go\n')
    data[g]['files']['src/.ignore']=sha(W/g/'src/.ignore')
    dump(W/(g+'.json'),data[g])
    print(g,len(data[g]['files']))
dump(D/'partitions.json',{g:sha(W/(g+'.json')) for g in groups})
