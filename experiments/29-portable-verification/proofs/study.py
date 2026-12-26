"""See registration.md. python3 study.py launch starts new sessions."""
from pathlib import Path
import concurrent.futures, json, os, random, shutil, subprocess, sys, tempfile, time
ROOT=Path(__file__).resolve().parent
EXP=ROOT.parents[1]
sys.path.insert(0,str(EXP/'23-property-discovery'))
import session
session.WORK=EXP.parent/'.lake/e29-proofs'
from session import read,write,sha
DATA=ROOT/'data'
OLD=EXP/'27-representation-optimisation/Models27.lean'
BUILD=ROOT.parent/'compact/data/manifest.json'

def goals(phase):
    scalar='∀ (seen : List Word) (x n : Nat), seen.length + 1 ≤ n → '
    four='∀ (seen : List Word) (x y z w n : Nat), seen.length + 4 ≤ n → '
    cond=scalar+'Step oddWord seen [x] (conditional oddWord x) (conditional oddWord x).length n'
    wide=four+'Step oddWord seen [x,y,z,w] (pack bytes oddWord x y z w) 4 n'
    if phase!='change':
        return dict(c0=cond,c1=scalar+'Step oddWord seen [x] (overwrite oddWord x) 1 n',packed=wide)
    size='(pack bytes oddWord x y z w).length'
    return dict(encoding=wide.replace('bytes','dword'),
        predicate=wide.replace('oddWord','evenWord'),scalarEven=cond.replace('oddWord','evenWord'),
        tailSafe=wide[:-3]+size+' n ∧ Protected seen [x,y,z,w] '+size,
        scalarSafe=cond+' ∧ Protected seen [x] (conditional oddWord x).length')

def base(phase,ancestor=''):
    s=(ROOT/'models/Spec.lean').read_text()
    if phase=='inherit':
        old=OLD.read_text().split('namespace Models27')[1].split('end Models27')[0]
        s='import Std\n'+old+'\ndef oddWord'+s.split('def oddWord')[1].split('-- First word')[0]+'def mask'+s.split('def mask')[1]
    if phase=='change':
        s+='\n'+ancestor+'\n'+(ROOT/'models/Changes.lean').read_text()
    return s

def plan():
    jobs=[]
    r=random.Random(2903)
    for phase,blocks in [('cold',3),('inherit',1),('change',3)]:
        for b in range(1,blocks+1):
            jobs.append([dict(key=f'{phase}-{a}{b}',phase=phase,route=a,block=b,cpu=c,
                         limit=110 if phase=='change' else 120)
                         for c,a in enumerate(r.sample('IPE',3))])
    return jobs

def prompt(phase,route,block,limit,**kw):
    method={
        'I':'Independent route. Prove each fixed implementation directly from the specification. Ordinary factoring and reuse of any lemmas you develop allowed.',
        'P':'Parameterised route. Define an executable family covering the fixed implementations and prove a reusable theorem over it. Specialise parameters for each result. Show equality to the fixed model by reduction or proof. Extend it as required.',
        'E':'Portable route. Prove a reusable contract about an arbitrary local block, independent of its executable structure. Show local refinement by each fixed implementation. Carry that contract forward where valid.'
    }[route]
    order=['c0','c1','packed'] if block!=2 else ['c0','packed','c1']
    note='You also have the inherited Models27 lemmas in Spec.lean.' if phase=='inherit' else ''
    if phase=='change':
        order=[['predicate','scalarEven','encoding','tailSafe','scalarSafe'],
               ['encoding','tailSafe','scalarSafe','predicate','scalarEven'],
               ['tailSafe','scalarSafe','predicate','scalarEven','encoding']][block-1]
        note="""Maintenance. Spec.lean contains your route's prior accepted work if any. Before new proofs write impact.txt identifying affected claims and any stale premises for all three changes. Branch independently from that same base for each of even predicate, dword row and strict writes (writes confined to committed prefix at every step). Never use one change's theorem for another. Can share base lemmas. Preserve route where possible."""
    return f"""Independent timed Lean 4.37.1 study. Hard budget {limit}s including tools from launch. Check python3 -c 'import time; print(time.monotonic()-float(open("origin").read()))'. Work quickly. Supplied folder only, no outside code, network, delegation. {method}
{note}
Prove all fixed targets in targets.json, order {order}. See Spec.lean. Edit Work.lean ONLY (plus impact.txt for maintenance). No import line, the checker imports Spec for you. Use theorem NAME : ∀ ... := by ... (or introduce binders). Ordinary defs, lemmas and tactics only. No sorry, admit, unsafe, metaprogramming, axioms, native_decide, # commands, set_option, overriding supplied code or names, namespaces or changing defaults. Submit with python3 check.py NAME [NAME ...] after each batch. Only completed PASS submissions before deadline count. Use all completed theorem names cumulatively. Avoid unfinished declarations. Submit partial solutions early, batch as useful. Do not run lean separately. Maximise coverage. No final writeup needed."""

def prior(job):
    if job['phase']!='change':return ''
    cold=read(DATA/('cold-'+job['key'].split('-')[1]+'.json.gz'))
    passes=[a for a in cold['attempts'] if a['ok'] and a['elapsed']<=cold['limit']]
    return passes[-1]['src'] if passes else ''

def one(job):
    out=DATA/(job['key']+'.json.gz')
    if out.exists():return
    os.sched_setaffinity(0,{job['cpu']})
    begin=time.monotonic()
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        phase=job['phase']
        s=base(phase,prior(job))
        (d/'Spec.lean').write_text(s)
        (d/'targets.json').write_text(json.dumps(goals(phase),indent=2,ensure_ascii=False))
        (d/'Work.lean').touch()
        shutil.copy(ROOT/'check.py',d)
        subprocess.run(['lean','-j1','-o','Spec.olean','Spec.lean'],cwd=d,check=True)
        prep=time.monotonic()-begin
        r=session.session(d,job['key'],prompt(**job),job['cpu'],job['limit'],['Work.lean','impact.txt'])
        r.update(prep=prep,job=job,attempts=[])
        if (d/'attempts').exists():
            for l in (d/'attempts').read_text().splitlines():
                try:r['attempts'].append(json.loads(l))
                except ValueError:r['truncated']=True
        write(out,r)
        print(r['key'],r['status'],round(r['elapsed']),[(round(a['elapsed']),a['names'])for a in r['attempts']if a['ok']],flush=True)
        assert r['thread'] and r['status'] in (0,-9)

def manifest():
    paths=[OLD,BUILD,EXP/'23-property-discovery/session.py']+[ROOT/p for p in ['check.py','study.py','registration.md','models/Spec.lean','models/Changes.lean']]
    return dict(plan=plan(),inputs={str(f.relative_to(EXP)):sha(f.read_bytes())for f in paths},
        targets={p:goals(p) for p in ['cold','change']},prompts={j['key']:prompt(**j)for w in plan()for j in w},
        lean=subprocess.check_output(['lean','--version'],text=True),codex=subprocess.check_output(['codex','--version'],text=True))
if __name__=='__main__':
    if sys.argv[1]=='freeze':write(DATA/'manifest.json',manifest())
    if sys.argv[1]=='launch':
        assert read(DATA/'manifest.json')==manifest()
        for wave in plan():
            print(time.strftime('%T'),wave,flush=True)
            with concurrent.futures.ThreadPoolExecutor(3) as pool:
                list(pool.map(one,wave))
