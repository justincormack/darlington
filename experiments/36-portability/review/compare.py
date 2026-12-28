import re,json,sys,subprocess
from pathlib import Path
from collections import Counter
sys.path.insert(0,'.')
import repair.loop as check
allb=set()
for g in ['early','late','fresh','transfer']:
    c=Counter()
    for r in map(json.loads,Path('results/'+g+'.jsonl').read_text().splitlines()):
        bymap=[q for q in map(json.loads,Path('results/'+g+'.replay').read_text().splitlines()) if q['arch']==r['arch'] and q['tag']==r['tag']]
        for pad,e in zip([0,32],r['links']):
            a=r['arch']
            file=Path('build')/g/r['tag']/a/f'bench{pad}'
            arm,start,raw,code=check.decode(file.read_bytes())
            allb.add(raw)
            lines=subprocess.check_output([a+'-linux-gnu-objdump','-dw','--disassemble=step',file],text=True).splitlines()
            inst={}
            for ln in lines:
                if not re.match(r'^\s*[0-9a-f]+:',ln): continue
                addr,data,*_=ln.split('\t')
                val=bytes.fromhex(data)
                inst[int(addr[:-1],16)]=val[::-1] if arm else val
            assert inst=={pc:bytes(i.bytes) for pc,i in code.items()},file
            v2,=[q for q in bymap if q['pad']==pad]
            for tag,ev in [('v1',e['proof']),('v2',v2)]:
                c[tag+' all']+=1
                if 'paths' not in ev: continue
                c[tag+' accepted']+=1
                c[tag+' paths']+=len(ev['paths'])
                for p in ev['paths']:
                    if p.get('feasible')==False:
                        c['infeasible']+=1
                        print(file,'infeasible',p['origin'],p['branches'])
                    if p['origin'] is not None and p['words']==0 and p['end']!='return':
                        c['rank']+=1
                    forms=[code[start+k] for k in p['steps']]
                    if arm:
                        assert all(not re.search(r'\b(?:[bhqsdv][0-9]+|[wx]18|sp)\b',i.op_str) for i in forms)
                    if p['words']:
                        assert p['words']<=6
    print(g,c)
print('distinct worker byte strings',len(allb))
