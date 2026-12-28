"""From the experiment directory, score native logs and pair with frozen AMD64."""
import csv, json, sys
from pathlib import Path
from statistics import median

here=Path('native')
classes='dense sparse short carry error kernel'.split()
manifest=json.loads((here/'manifest.json').read_text())
links={(r['group'],r['tag'],r['pad']):r for r in manifest if 'tag' in r}

def read(name):
    rows={}
    steal=0
    with (here/(name+'.csv')).open() as f:
        for r in csv.DictReader(f):
            g,b,p,t=r['group'],int(r['block']),int(r['pad']),r['tag']
            key=(g,b,p,t)
            assert key not in rows and p in (0,32)
            label='ref' if t=='dup' else t
            origin='supplement' if t.endswith('Alt') else 'early' if t.endswith('dual') else g
            assert r['hash']==links[origin,label,p]['hash']
            assert int(r['seed'])==dict(calibrate=3623,train=36180).get(name,360700+b)
            rows[key]=[int(r[c]) for c in classes]
            assert min(rows[key])>0
            steal+=int(r['steal_ticks'])
    print(name,len(rows),'samples, steal ticks',steal)
    return rows

def pairs(rows,g,t,base,n=9):
    return [[ [a/b for a,b in zip(rows[g,i,p,t],rows[g,i,p,base])]
              for i in range(1,n+1)] for p in (0,32)]

def stats(rows,g,t,base,n=9):
    return [[median(v) for v in zip(*samples)] for samples in pairs(rows,g,t,base,n)]

def passes(ratios):
    return all(r[0]<.95 and max(r[:4])<=1.05 for r in ratios)

def preflight():
    checks=(here/'check.log').read_text().splitlines()
    assert checks==[f"{r['file']} {r['hash']} {r['oracle']}" for r in manifest if 'oracle' in r]
    print('correctness',len(checks))
    calibration=read('calibrate')
    assert len(calibration)==36
    for r in stats(calibration,'early','dup','ref'):
        print('duplicate',*[round(x,4) for x in r])
        assert max(abs(1-x) for x in r[:4])<=.05
    training=read('train')
    assert len(training)==24
    for t in ['Aactive','Dactive']:
        ratios=stats(training,'late',t+'Alt',t,3)
        print(t,'nominate',passes(ratios))
        for r in ratios: print(*[round(x,4) for x in r])
    return training

def x86():
    rows={}
    for g in ('early','late'):
        src=Path('results')
        hashes={(r['tag'],i*32):l['hash'] for r in map(json.loads,(src/(g+'.jsonl')).read_text().splitlines())
                if r['arch']=='x86_64' for i,l in enumerate(r['links'])}
        with (src/(g+'.csv')).open() as f:
            for r in csv.DictReader(f):
                t,p,b=r['tag'],int(r['pad']),int(r['seed'])-360700
                assert r['hash']==hashes['ref' if t=='dup' else t,p]
                rows[g,b,p,t]=[int(r[k]) for k in classes]
    return rows

def report(mode,rows):
    expected={(g,i,p,t) for g in ('early','late') for i in range(1,10) for p in (0,32)
              for t in {t for (group,t,pad) in links if group==g or (g=='late' and group=='supplement')}
              | ({'Adual','Ddual','dup'} if g=='late' else {'dup'})}
    assert rows.keys()==expected
    with (here/(mode+'.tsv')).open('w') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow('group tag baseline pad class median_ratio MAD ns_per_call'.split())
        for g,t in sorted({(g,t) for g,_,_,t in rows}):
            bases=['ref']
            if t.endswith('Alt'): bases.append(t[:-3])
            if t in ('Aactive','Dactive'): bases.append(t[0]+'dual')
            if t in ('Acommon','Ccommon'): bases.append(t[0]+'base')
            if t in ('Afinal','Dfinal'): bases.extend([t[0]+'prior',t[0]+'active'])
            if t=='Dfinal': bases.append('Afinal')
            for base in bases:
                for pad,block in zip((0,32),pairs(rows,g,t,base)):
                    for i,vals in enumerate(zip(*block)):
                        m=median(vals)
                        dev=median(abs(v-m) for v in vals)
                        ns=median(rows[g,b,pad,t][i] for b in range(1,10))/(190*[8,8,256,8,16,64][i])
                        w.writerow([g,t,base,pad,classes[i],f'{m:.5f}',f'{dev:.5f}',f'{ns:.2f}'])
                if base=='ref' or t.endswith('Alt'):
                    a=stats(rows,g,t,base)
                    print(g,t,base,*[round(max(v),4) for v in zip(*a)],'gate',passes(a))

def worst(rows,g,tag):
    return [max(v) for v in list(zip(*stats(rows,g,tag,'ref')))[:4]]

def joint(amd,arm,name):
    with (here/name).open('w') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(['group','checkpoint','AMD64','Arm64',*[target+'_'+k for target in ['x','arm','joint']
                    for k in classes[:4]],'x_worst','arm_worst','joint_worst'])
        for g,tasks in [('early',['base','dual']),('late',['shift','active','tune','prior','final','repeat','activeAlt','finalAlt'])]:
            for task in tasks:
                for a in ('ABCD' if g=='early' else 'AD'):
                    x=a+{'shift':'shift' if a=='A' else 'dualLocal',
                         'tune':'active' if a=='A' else 'tune'}.get(task,task.removesuffix('Alt'))
                    y=a+{'shift':'dual','tune':'active'}.get(task,task)
                    u,v=worst(amd,g,x),worst(arm,g,y)
                    both=list(map(max,u,v))
                    w.writerow([g,task,x,y,*[f'{q:.5f}' for q in [*u,*v,*both,max(u),max(v),max(both)]]])

def origins():
    source=json.loads((here/'origin.json').read_text())
    rows={}
    with (here/'origin.csv').open() as f:
        for r in csv.DictReader(f):
            t,p,b=r['tag'],int(r['pad']),int(r['seed'])-360700
            link=source['links'][p//32] if t=='Mbase' else links['early',t,p]
            assert r['hash']==link['hash']
            rows['origin',b,p,t]=[int(r[k]) for k in classes]
    assert len(rows)==72
    with (here/'origin.tsv').open('w') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(['tag','baseline','pad','class','median_ratio','MAD'])
        for t,base in [('Abase','ref'),('Dbase','Mbase')]:
            for pad,block in zip([0,32],pairs(rows,'origin',t,base)):
                for k,v in zip(classes,zip(*block)):
                    m=median(v)
                    w.writerow([t,base,pad,k,f'{m:.5f}',f'{median(abs(i-m) for i in v):.5f}'])

if __name__=='__main__':
    preflight()
    if 'preflight' not in sys.argv:
        origins()
        amd=x86()
        for mode,dest in [('reserve','joint.tsv'),('repeat','joint-repeat.tsv')]:
            rows=read(mode)
            report(mode,rows)
            joint(amd,rows,dest)
