"""Package only identified Arm64 executables, test bytes, runtime and runner."""
from pathlib import Path
import os, json, hashlib, runpy, tarfile

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

files={}
records=[]
def include(p,expected=None,*,label=None,**fields):
    name=label or str(p)
    actual=digest(p)
    if expected is not None:
        assert actual==expected,(name,actual,expected)
    assert name not in files
    files[name]=p
    records.append(dict(file=name,hash=actual,**fields))

for group in ('early','late','fresh','supplement'):
    src=Path('native' if group=='supplement' else 'results')/(group+'.jsonl')
    for r in map(json.loads,src.read_text().splitlines()):
        if r['arch']!='aarch64': continue
        assert r['sources']==[digest(Path(p)) for p in r['files']]
        for pad,l in zip([0,32],r['links'],strict=True):
            p=Path('build')/group/r['tag']/'aarch64'/f'bench{pad}'
            include(p,l['hash'],group=group,tag=r['tag'],pad=pad,oracle=l['oracle'])

for n in ('arm-r','arm-d'):
    include(Path('pilot/build')/n,json.loads(Path('pilot/'+n+'.evidence').read_text())['sha256'],
            group='pilot',oracle='1740 passed')

ir=Path('ir/diagnostic')
hashes={n:h for h,n in (line.split() for line in (ir/'results/outputs.sha256').read_text().splitlines())}
for line in (ir/'results/smoke.txt').read_text().splitlines():
    if line.startswith('aarch64 '):
        arch,variant,expected=line.split(' ',2)
        name='build/'+arch+'-'+variant
        include(ir/name,hashes[name],group='ir',oracle=expected)

os.chdir('fixed')
data=runpy.run_path('test.py')
os.chdir('..')
cases=Path('build/fixed.bin')
cases.write_bytes(data['cases'])
tests=Path('fixed/raw/tests.txt').read_text().splitlines()
include(cases,tests[0].split()[-1])
for line in tests:
    if line.startswith('build/arm64/'):
        path,ident,status,output=line.split()
        assert status=='PASS'
        include(Path('fixed')/path,ident,group='fixed',oracle=output)

for n in ('ld-linux-aarch64.so.1','libc.so.6'):
    include(Path('/usr/aarch64-linux-gnu/lib')/n,label=n)
include(Path('native/run.py'))
manifest=Path('native/manifest.json')
manifest.write_text(json.dumps(records,indent=2)+'\n')
with tarfile.open('build/native.tar.gz','w:gz') as out:
    out.add(manifest)
    for name,p in files.items():
        out.add(p,arcname=name,recursive=False)
