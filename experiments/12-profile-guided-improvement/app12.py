"""Locked ripgrep release builds and real-process requests."""
from corpus12 import *
import sys
import random


def folder(a):
    return WORK/('app-'+a)


def binary(a):
    return folder(a)/'rg'


def verify_corpus(group):
    rows=[r for r in read('corpus') if r['group']==group]
    assert len(rows)==799
    for r in rows:
        assert sha(WORK/group/'src'/r['path'])==r['sha']


def call(exe,g,i,capture=False):
    cmd=args(exe,g,i)
    p=sp.run(cmd,cwd=WORK/g,env=ENV,stdout=sp.PIPE if capture else sp.DEVNULL,stderr=sp.PIPE)
    assert p.returncode in [0,1] and not p.stderr,(p.returncode,p.stderr[:300])
    return p.returncode,p.stdout


def truth(group):
    verify_corpus(group)
    rows=[]
    for i in range(4):
        code,b=call(binary('A'),group,i,True)
        assert (code==1)==(i==1)
        rows.append([i,code,len(b),b.count(b'\n'),hashlib.sha256(b).hexdigest()])
    save(group+'-truth','query exit bytes lines sha',rows)


def check(exe,group):
    for r in read(group+'-truth'):
        code,b=call(exe,group,int(r['query']),True)
        assert code==int(r['exit']) and hashlib.sha256(b).hexdigest()==r['sha'],(exe,group,r)


def train(mix,exe):
    jobs=training(mix)
    for g,i in jobs:
        assert call(exe,g,i)[0]==int(i==1)
    return len(jobs)


def build(a,src='rg',mix=None,extra=()):
    d=folder(a)
    reset(d)
    source=WORK/src
    def compile(out,flags):
        return cargo(source,out,'rg',flags,extra)
    rec=dict(src=src,mix=mix,lock=sha(source/'Cargo.lock'))
    flags=''
    if mix:
        rec['training']=profile(d,compile,lambda exe:train(mix,exe))
        flags='-Cprofile-use='+str(d/'merged.profdata')
    rec['build']=compile(binary(a),flags)
    rec['metrics']=metrics(binary(a))
    rec['patch']=hashlib.sha256(run(['git','diff','HEAD'],source).encode()).hexdigest()
    record('app-'+a,rec)
    print(a,rec['metrics'],flush=True)


if __name__=='__main__':
    if sys.argv[1]=='baseline':
        d=folder('A')
        reset(d)
        meta=cargo(WORK/'rg',d/'rg','rg')
        record('app-A',dict(**meta,metrics=metrics(d/'rg')))
    if sys.argv[1]=='pilot':
        for g in ('train','dev'):
            truth(g)
        build('B',mix='primary')
        check(binary('B'),'train')
    elif sys.argv[1]=='train':
        train(sys.argv[3],binary(sys.argv[2]))
