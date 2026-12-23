"""Reproduce the extra reference introduced by inlining a test in the service."""
from run import P, output, BIN, CLANG, save, re, shlex


def pilot():
    text = (P/'Main.lean').read_text()
    # Restore the original check inside the loop in both services.
    for _ in range(2):
        a = text.index('@[noinline] def verifySaved')
        b = text.index('-- The downstream',a)
        check = text[text.index('  let cells :=',a):b].rstrip()
        text = text[:a]+text[b:]
        text = text.replace('      verifySaved previous c t oracle sums',
                            '\n'.join('    '+x for x in check.splitlines()),1)
    (P/'Pilot.lean').write_text(text)
    ir = output('lake','env','lean','-Dtrace.compiler.ir.result=true',
                '-c','Pilot.c','Pilot.lean',cwd=P)
    (P/'Pilot.ir').write_text(ir)
    c,n = re.subn(r'(\w+ = lean_array_set\((\w+),)',
        r'if (!lean_is_exclusive(\2)) printf("copy "); \1',(P/'Pilot.c').read_text())
    assert n
    (P/'Hook.c').write_text('extern int printf(const char *, ...);\n'+c)
    output(BIN/'leanc','-O3','-DNDEBUG','-DLEAN_EXPORTING','-c','Hook.c',cwd=P)
    b = P/'.lake/build'
    args = shlex.split((b/'bin/service.rsp').read_text())
    args[args.index(str(b/'ir/Main.c.o.export'))] = 'Hook.o'
    output(CLANG,'-o','hook',*args,cwd=P)
    rows = []
    for caller in ['early','audit']:
        for w in [512,4095]:
            for s in [1,16]:
                checks = []
                for name,exe in [('inside','hook'),('separate','probe')]:
                    events = output(P/exe,'box','current',caller,str(w),str(s),'scan','1','0','0').split()
                    copies = events.count('copy')
                    assert copies==(2 if caller=='audit' else int(name=='inside'))
                    checks.append(events[-1])
                    rows.append([caller,w,s,name,copies,events[-1]])
                assert checks[0]==checks[1]
    save('lifetime','caller width stride check copies digest',rows)


if __name__=='__main__':
    pilot()
