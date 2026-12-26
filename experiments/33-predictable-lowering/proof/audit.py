"""Independent consistency checks across stored packets, traces and receipts."""
from deliver import *
def verify_links():
    stages=[]
    for stage in ('base','alloc','even'):
        for k in keys:
            if k[0]!='C' and stage=='even':continue
            name='D'+k[1] if stage=='even' else k
            src=cli.read(R.parent/'data/build'/(name+'base.json.gz'))['source']
            packet=read('cases/'+k)
            assert (src==packet['stamp']['source'])==(stage!='even')
            suffix='allocRb' if stage=='alloc' else 'baseR3'
            pair=[]
            for p in (0,32):
                key=name+suffix+str(p)
                record=read('changes/'+key)
                r=record['record']
                f=file(k,p).parents[1]/(name+suffix)/f'{p}.so'
                assert h(f)==r['link']==record['trace']['link']
                assert r['sameFile']==r['sameListing']==(stage=='base')
                assert all(len(v)==1 for v in r['roles'].values())
                base=read('changes/'+k+'baseR3'+str(p))['record']
                assert (base['roles']==r['roles'])==(stage!='alloc')
                if k[0]=='B':
                    slot=k+('alloc' if stage=='alloc' else '')+str(p)
                    diag=read('diagnostic/'+slot)
                    result=diag['record']
                    if result.get('result')=='unresolved':
                        assert stage=='alloc' and k=='BE'
                    else:
                        cert=result['cert']
                        assert cert['image']['binary']==r['link']
                        assert [cert['image']['start'],cert['image']['stop']]==r['region']
                        assert r['roles']['sum']==result['header']['acc']
                        assert r['roles']['cursor']==[reg for reg,val in result['header']['regs'].items() if val=='i+s']
                        lut,=[reg for reg,name0 in result['header']['const'].items() if name0=='lut']
                        assert 'ymm'+str(r['detail'][3])==lut
                        pc,raw,*ops=r['detail']
                        assert [pc,raw,'vpshufb',', '.join('ymm'+str(i) for i in ops)] in cert['image']['raw']
                    if stage=='base':assert packet['cert']['step']==r['detail']
                if k[0]=='C':
                    assert r['detail']==[False]
                    assert r['link'] in read('tables/'+stage+'0')['record']['src']
                if k[0]=='T':
                    assert r['detail']==[['xor','rdi, rsi'],['popcnt','rax, rdi'],['ret','']]
                rows=decode(f)[1]
                for _,_,mn,operand,raw,data in rows:
                    if not data:continue
                    width=128 if mn=='lea' else {'qword':8,'dword':4,'xmmword':16,'ymmword':32}[operand.split('ptr')[0].split()[-1]]
                    assert len(bytes.fromhex(data[1]))==width
                pair.append(norm(rows))
                stages.append(dict(stage=stage,key=name+suffix,pad=p,source=src,link=r['link'],
                    hit=r['sameFile'] and r['samePremises'],rebind=record['check'],gdb=record['trace']['wall'],
                    infer=record['infer'],visits=len(record['trace']['obs']['states']),roles=json.dumps(r['roles'])))
            assert pair[0]==pair[1]
    cli.table(D/'bindings.csv',stages)
    for stage in ('base','alloc','even'):
        print(stage,{col:round(sum(r[col] for r in stages if r['stage']==stage),6) for col in ['rebind','gdb','infer','visits']})
if __name__=='__main__':
    verify_links()
    q=cli.read(D/'delivery.json')
    print('model',q['model'],'delivery',{j:round(sum(q[k][j] for k in keys),4) for j in q[keys[0]]})
    print('warm hit',sum(read('faults/'+k)['same']['wall'] for k in keys))
    for folder in ['projection','diagnostic','tables']:
        for stage in ['base','alloc','even']:
            subset=[cli.read(f) for f in (D/folder).glob('*.gz') if ('alloc' if 'alloc' in f.name else 'even' if 'even' in f.name else 'base')==stage]
            if subset:print(folder,stage,{col:round(sum(r.get(col,0) for r in subset),4) for col in ['wall','symbolic','lean','generate','check']})
