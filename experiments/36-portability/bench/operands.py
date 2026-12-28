"""Post-review Arm64 operand restriction. Recheck original and extended verdicts."""
import json,sys,hashlib
from pathlib import Path
import capstone as cs
sys.path.insert(0,'.')
from pilot import loop as first
from repair import loop as second

# Integer leaf subset. Restrict even caller-saved vector and platform registers.
allowed={f'{k}{i}' for k in 'xw' for i in range(18)} | {'xzr','wzr','nzcv','lr','x30'}
def audit(blob):
    arm,start,raw,code=first.decode(blob)
    assert arm
    for i in code.values():
        rd,wr=i.regs_access()
        regs=set(rd+wr)
        for op in i.operands:
            if op.type==cs.CS_OP_REG: regs.add(op.reg)
            if op.type==cs.CS_OP_MEM: regs.update([op.mem.base,op.mem.index])
        bad={i.reg_name(r) for r in regs if r}-allowed
        if bad: raise ValueError((i.address-start,str(i),sorted(bad)))

def check(blob,cfg,checker):
    audit(blob)
    return checker.verify(blob,cfg)

def run(blob,old,new):
    digest=hashlib.sha256(blob).hexdigest()
    for item,checker in [(old,first),(new,second)]:
        audit(blob)
        try:
            v=check(blob,json.loads(Path(item['map']).read_text()),checker)
        except Exception as e:
            assert 'error' in item and str(e)[:24] in item['error']
            print(digest,checker.__name__,'retained refusal')
        else:
            assert v['sha256']==digest
            def paths(rows):
                return [{k:v for k,v in r.items() if k not in ('ms','feasibility_ms')} for r in rows]
            assert paths(v['paths'])==paths(item['paths'])
            print(digest,checker.__name__,len(v['paths']))

if __name__=='__main__':
    for group in ('early','late','fresh'):
        newer={(r['arch'],r['tag'],r['pad']):r for r in map(json.loads,open('results/'+group+'.replay'))}
        for rec in map(json.loads,open('results/'+group+'.jsonl')):
            if rec['arch']!='aarch64': continue
            for pad,link in zip([0,32],rec['links']):
                blob=(Path('build')/group/rec['tag']/'aarch64'/f'bench{pad}').read_bytes()
                new=newer['aarch64',rec['tag'],pad]
                assert hashlib.sha256(blob).hexdigest()==link['hash']==new['hash']
                run(blob,link['proof'],new)
    for name in ('arm-r','arm-d'):
        blob=Path('pilot/build/'+name).read_bytes()
        data={'map':'pilot/'+name+'.json','paths':json.loads(Path('pilot/'+name+'.evidence').read_text())['paths']}
        for checker in [first,second]:
            res=check(blob,json.loads(Path(data['map']).read_text()),checker)
            print(name,res['sha256'],checker.__name__,len(res['paths']))
    from review.control import test
    for checker in [first,second]:
        try: check(test,json.loads(Path('workers/C/base/arm.json').read_text()),checker)
        except ValueError as error:
            assert 'd8' in str(error)
            print('restricted',checker.__name__,error)
        else: raise RuntimeError('missed D8 mutation')
