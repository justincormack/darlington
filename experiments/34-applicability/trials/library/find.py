import json,time
from pathlib import Path
start=time.process_time()
def candidates():
    for module in ['east','north','west','south']:
        prog=json.loads(Path('../../corpus/'+module+'.json').read_text())
        for f,body in prog.items():
            definitions={}
            for name,op,*args in body:
                definitions[name]=(op,args)
                if op=='call':
                    k=args[0]
                    while definitions[k][0]=='id': k=definitions[k][1][0]
                    op=definitions[k][1][0]
                if op in ('pack','update'):
                    profile=definitions[args[-2]][1][0]
                    if profile==0 or (op=='pack' and profile==2):
                        yield '.'.join([module,f,name]),op,profile
if __name__=='__main__':
    ids=[s for s,p,i in candidates()]
    Path('initial.json').write_text(json.dumps(ids,indent=2))
    print(ids, time.process_time()-start,time.time()-float(Path('start.txt').read_text()))
