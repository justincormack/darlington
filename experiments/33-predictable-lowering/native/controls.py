"""Public assembly positives and injected faults in the native caller."""
import json
import resource
import subprocess as sp
import time
from run import HERE, WORK, EXE, cpu, sha, test

def main():
    t=time.time()
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    EXE.parent.mkdir(parents=True,exist_ok=True)
    sp.run(['gcc','-O3','-march=x86-64-v3','-Wall','-Wextra','-Werror',
            'native.c','probe.S','-ldl','-o',EXE],cwd=HERE,check=True)
    public=HERE.parents[1]
    sources={'B':public/'27-representation-optimisation/bitmap/matched.s',
             'C':public/'27-representation-optimisation/compact/matched.s',
             'T':public/'31-producer-evidence/src/base.S'}
    cases={'stack':('T','mov byte ptr [rsp-4097],0',1),
           'guard':('T','mov r11,[rdi+rsi*8]',-11),
           'input':('T','test rsi,rsi\n jz 1f\n mov byte ptr [rdi],0\n1:',-11),
           'register':('T','xor ebx,ebx',1),
           'direction':('T','std',1),
           'wrong':('T','mov eax,1\n ret',1),
           'output':('C','mov byte ptr [rdx+rsi*8],0',-11),
           'scratch':('B','mov byte ptr [r9],0',-11)}
    for task in sources:
        cases[task]=(task,'',0)
    rows={}
    for name,(task,inject,expected) in cases.items():
        src=sources[task].read_text().replace('worker','work')
        assert 'work:' in src
        src=src.replace('work:',f'work:\n    {inject}')
        path=EXE.parent/f'{name}.so'
        sp.run(['gcc','-nostdlib','-shared','-Wl,-z,noexecstack','-x','assembler',
                '-o',path,'-'],input=src,text=True,check=True)
        row=rows[name]=test(task,path)
        print(name,row['status'],row.get('error','').strip(),flush=True)
        assert row['status']==expected
    result=dict(results=rows,exe_sha256=sha(EXE),start=t,end=time.time(),children_cpu=cpu(),
                peak_child_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    print(json.dumps(result,indent=2),file=(HERE/'controls.json').open('w'))

if __name__=='__main__':
    main()
