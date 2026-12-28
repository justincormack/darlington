import os,sys,hashlib,json,subprocess,time,collections,io
from pathlib import Path
sys.path.insert(0,'.')
import pilot.loop as v1,repair.loop as v2
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection
def sha(b):return hashlib.sha256(b).hexdigest()
def clean(p):return [{k:v for k,v in r.items() if k not in ('ms','feasibility_ms')} for r in p]
print('checkers',*[sha(Path(v.__file__).read_bytes()) for v in (v1,v2)])
seen={}
items=[]
for g in sys.argv[1:]:
  recs=list(map(json.loads,Path(f'results/{g}.jsonl').read_text().splitlines()))
  rep=list(map(json.loads,Path(f'results/{g}.replay').read_text().splitlines()))
  print(g,len(recs),len(rep))
  assert len(rep)==2*len(recs)
  for r in recs:
    assert r['sources']==[sha(Path(f).read_bytes()) for f in r['files']]
    for pad,l in zip([0,32],r['links'],strict=True):
      t,a=r['tag'],r['arch']
      file=Path('build')/g/t/a/f'bench{pad}'
      b=file.read_bytes()
      h=sha(b)
      assert h==l['hash']
      old=l['proof']
      new,=[c for c in rep if (c['tag'],c['arch'],c['pad'],c['hash'])==(t,a,pad,h)]
      arm,start,raw,code=v2.decode(b)
      assert old['leaf']==raw.hex()==new['leaf']
      assert [start,len(raw)]==l['symbols']['step']
      assert arm==(a=='aarch64')
      elf=ELFFile(io.BytesIO(b))
      assert len([s for s in elf.iter_segments() if s['p_type']=='PT_LOAD' and s['p_vaddr']<start+len(raw) and s['p_vaddr']+s['p_memsz']>start])==1
      for sec in elf.iter_sections():
        if isinstance(sec,RelocationSection):
          assert not any(start-8<x['r_offset']<start+len(raw) for x in sec.iter_relocations())
      if 'paths' in new:
        steps={z for p in new['paths'] if p['feasible'] for z in p['steps']}
        assert all((x-start in steps or i.mnemonic=='nop') for x,i in code.items()),[i for x,i in code.items() if x-start not in steps]
      if raw not in seen:
        seen[raw]=file
        print('distinct',file,len(raw),old['map'],new['map'],old.get('error','pass'),new.get('error','pass'))
        with open('review/disassembly.log','a') as f:
          print('\n',file,raw.hex(),json.loads(Path(new['map']).read_text()) if Path(new['map']).exists() else '-',file=f,flush=True)
          subprocess.run([a+'-linux-gnu-objdump','-d','--disassemble=step','-w',str(file)],stdout=f,check=True)
      items.append((file,b,old,new))
print(len(items),len(seen))
counts=collections.Counter()
for file,b,old,new in items:
  for tag,v,e in [('v1',v1,old),('v2',v2,new)]:
    mp=Path(e['map'])
    if not mp.exists():
      assert e['error']=='no map'
      counts[tag+' missing']+=1
      continue
    try:
      p=v.verify(b,json.loads(mp.read_text()))
    except Exception as exc:
      print(file,tag,'refusal',repr(exc)[:160])
      assert 'error' in e and repr(exc)[:60]==e['error'][:60],e
      counts[tag+' refusal']+=1
      continue
    assert clean(p['paths'])==clean(e['paths'])
    counts[tag+' pass']+=1
    counts[tag+' segments']+=len(p['paths'])
    counts[tag+' dead']+=sum(not i.get('feasible',True) for i in p['paths'])
    print(file,tag,len(p['paths']))
print(counts)
