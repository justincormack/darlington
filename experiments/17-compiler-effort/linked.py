"""Inspect named ranges in the linked timed executables, without changing emission."""
from score import *
def inspect(app,exe):
    symbols=sp.check_output(['nm','-S','-C',exe],text=True).splitlines()
    for line in symbols:
        fields=line.split(None,3)
        if len(fields)!=4 or fields[2] not in ['t','T']:continue
        a,n,_,name=fields
        if app=='grid':
            if not name.startswith('activity_grid::stream::<') or not name.endswith(', false, false>'):continue
            region='stream'
        elif app=='rg':
            if name!='<ignore::dir::Ignore>::add_child_path':continue
            region='add_child_path'
        else:
            if name not in ['unicode_table_generator::main','unicode_table_generator::merge_ranges']:continue
            region=name.split('::')[-1]
        start=int(a,16)
        size=int(n,16)
        text=sp.check_output(['objdump','-d','--no-show-raw-insn','--start-address='+hex(start),
            '--stop-address='+hex(start+size),exe],text=True)
        ops=re.findall(r'^\s*[0-9a-f]+:\s+(\w+)',text,re.M)
        assert ops
        yield [region,hex(start),size,len(ops),ops.count('call'),ops.count('paddq')]
def linked(out,profiles):
    rows=[]
    for app in APPS:
        for p in profiles[app]:
            for v in 'OID':
                for m in ['clean','inner']:
                    exe=binary(app,v,p,m)
                    assert sha(exe)==load(dest(app,v,p,m))['sha']
                    found=list(inspect(app,exe))
                    assert len(found)==(2 if app=='unicode' else 1),(exe,found)
                    for row in found:rows.append([app,m,v,p,*row])
    table(out,'linked','app mode source profile region address bytes instructions calls paddq',rows)
if __name__=='__main__':linked(D,{a:BASIC for a in APPS})
