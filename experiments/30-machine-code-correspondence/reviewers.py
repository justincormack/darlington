"""Independent staged rule reviews, one reviewer for each four-version sequence."""
from evaluate import *
import difflib
recorder="""import json,time,sys,pathlib
P=pathlib.Path
s=int(sys.argv[1])
log=P('reviews')
assert (len(log.read_text().splitlines()) if log.exists() else 0)==s
text=P('notes.md').read_text()
assert len(text)>50
elapsed=time.monotonic()-float(P('origin').read_text())
with log.open('a') as f:f.write(json.dumps(dict(stage=s,at=elapsed,text=text))+'\\n')
print(round(420-elapsed), 'seconds remain')
"""
prompt="""Audit four successive checker versions in one sequence. Isolated experiment, use only supplied files. No network, git, delegation or other task directories. Hard 420s total from launch, python3 left.py. Read task.md as contract for the submitted checkers (do NOT implement it), protocol.md as evaluator contract. You have v0.py to v3.py, changes1..3.diff, results0..3.json, kit.py, disassembly including premises in asm/ID.txt for pad0, and roles.json both pads. Results list ONLY intact status ok calls. Empty results may occur. The independent operand and branch cross-check runs separately on every original. Evaluate the delivered argument on actual accepted applications. Identify which mechanisms are used, check rules for input/mask/table/paired lanes, cursor/stores and bounds, sums, live roles, guard and exit, hint dependence. Main local theorem conditional on recorded entry roles. No need to re-prove caller, tail or role initialisation. Distinguish actual missing justification on supplied cases vs hypothetical limitations on other inputs. Missing proof on any accepted case yields an audit exclusion (list concrete IDs, reasons). Do not fill an author's missing checks with independent checker results.
Review v0 first then each diff and accepted applications in turn. For EACH stage overwrite notes.md with a brief specific review, rule evidence, gaps, IDs of all exclusions or explicitly none, which modes. Immediately run python3 record.py 0 (then 1,2,3) for each, in order. reviews is the authoritative record, don't edit it. Only notes recorded by record.py count. Budget ~150 s initial, 80 s per update, prioritise covering all stages. No need to wait. End with summary."""
def review(j):
    fname=D/'review'/f'{j}.json.gz'
    if fname.exists():return
    with tempfile.TemporaryDirectory() as tmp:
        t0=time.monotonic()
        d=Path(tmp)
        for f in ['left.py','kit.py','task.md','roles/protocol.md','roles/roles.json']:
            shutil.copy(ROOT/f,d)
        (d/'record.py').write_text(recorder)
        (d/'limit').write_text('420')
        (d/'asm').mkdir()
        roles=read(d/'roles.json')
        for key,h in roles.items():
            if not key.endswith('.0'):continue
            lines=subprocess.check_output(['objdump','-d','--disassemble=work','--no-show-raw-insn','-Mintel',W/'links'/key],text=True)
            (d/'asm'/(key[:-2]+'.txt')).write_text(json.dumps(h)+'\n'+lines[lines.find('Disassembly'):])
        old=''
        for s in range(4):
            src=read(archive(j,s))['watched'].get('checker.py','')
            (d/f'v{s}.py').write_text(src)
            if s:
                (d/f'changes{s}.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),src.splitlines(True))))
            old=src
            out=read(path(j,s,False))
            claims={m:{k:r['result'] for k,r in out[m]['rows'].items() if k in roles and r['result']['status']=='ok'} for m in ('blind','hint')}
            (d/f'results{s}.json').write_text(json.dumps(claims))
        prep=time.monotonic()-t0
        c=cpu()
        a=session(d,'review-'+j,prompt,cpus[j],420,['reviews','notes.md'])
        a.update(prep=prep,child_cpu=cpu()-c)
        write(fname,a)
        print(j,a['status'],a['elapsed'],len(a['watched'].get('reviews','').splitlines()),flush=True)
if __name__=='__main__':
    with concurrent.futures.ProcessPoolExecutor(6) as pool:
        list(pool.map(review,jobs))
