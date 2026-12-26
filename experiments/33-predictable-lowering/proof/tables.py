"""E29 data only. Mask formation and consumption still require review."""
from deliver import *
def generate(suffix,bad):
    prev=R.parents[1]/'29-portable-verification'
    src=(prev/'proofs/models/Spec.lean').read_text()+'\n'
    src+=cli.read(prev/'proofs/data/cold-E1.json.gz')['attempts'][-1]['src']+'\n'
    src+=(prev/'compact/Transfer.lean').read_text()+'\n#print axioms transfer\n'
    for key in 'HEI':
        k=('D' if suffix=='even' else 'C')+key+('allocRb' if suffix=='alloc' else 'baseR3')
        for p in (0,32):
            f=file('C'+key,p).parents[1]/k/f'{p}.so'
            row=read('changes/'+k+str(p))['record']
            assert h(f)==row['link'] and row['detail']==[False]
            data,=[bytes.fromhex(t[1]) for _,_,m,s,_,t in decode(f)[1] if m=='lea' and t]
            values=[list(data[8*i:8*i+8]) for i in range(16)]
            if bad and key=='H' and not p:values[1][0]^=1
            name='linked_'+k+'_'+str(p)
            src+=f'-- {h(f)}\ndef {name} : List (List Nat) := {values}\n'
            src+=f'theorem {name}_valid : Valid {name} := by unfold Valid; decide\n#print axioms {name}_valid\n'
    return src
if __name__=='__main__':
    for suffix in sys.argv[2:]:
        for bad in (False,True):
            start=time.monotonic()
            src=generate(suffix,bad)
            t=time.monotonic()
            loc=W/'Rows.lean'
            loc.write_text(src)
            r=subprocess.run(['lean',loc],text=True,capture_output=True,timeout=40)
            tm=time.monotonic()-t
            assert bool(r.returncode)==bad,(r.returncode,r.stdout,r.stderr)
            if bad:assert 'error: Tactic `decide`' in r.stdout
            else:
                ax=re.findall(r'depends on axioms: \[(.*?)\]',r.stdout)
                assert len(ax)==7 and all(set(row.split(', '))<={'propext','Quot.sound','Classical.choice'} for row in ax)
            name='tables/'+suffix+str(int(bad))
            result=dict(src=src,stdout=r.stdout,rc=r.returncode)
            if sys.argv[1]=='collect':write(name,dict(generate=t-start,check=tm,record=result))
            else:assert read(name)['record']==result
            print(suffix,bad,round(tm,3))
