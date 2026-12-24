"""Generate the inputs before examining any runtime results."""
from sources import *
import csv
GRID=[
 ('dense','early',3073,1,'scan',2,1,40),
 ('strided','required',3583,13,'scan',5,0,48),
 ('external','early',2491,1,'distinct',1,0,18),
 ('sparse','required',6419,19,'distinct',2,1,26),
 ('repeated','early',2687,2,'mixed',2,1,22),
 ('audit','audit',2179,5,'mixed',6,0,24)]
RG_JOBS={'literal':['-F','unsafe'],'miss':['-F','DarlingtonNoMatch170529'],
         'regex':['-c','(pub |unsafe )?(fn|struct|enum) [A-Za-z_]+'],'print':['-F','    ']}
UCD=['UnicodeData.txt','DerivedCoreProperties.txt','PropList.txt','SpecialCasing.txt','ReadMe.txt']
def grid():
    # Run the existing independent packet model in its own import environment.
    code="""from verify import reference,packets
import sys,json
for name,c,w,s,m,q,left,n in json.loads(sys.argv[1]):
    with open(sys.argv[2]+'/'+name,'w') as f:
        for packet in packets(w,s,m):print(packet.hex(),file=f)
    print(reference(w,s,m,q,left,c=='audit'))
"""
    ans=sp.check_output([sys.executable,'-c',code,json.dumps(GRID),str(W)],cwd=E.parent/'05-activity-grid')
    return {r[0]:dict(case=r,sha=sha(W/r[0]),expect=int(h)) for r,h in zip(GRID,ans.splitlines(),strict=True)}
def prepare():
    data={'grid':grid(),'unicode':{},'rg':{}}
    for name in ['ucd','fallback']:
        path=W/name/'unicode-downloads'
        path.mkdir(parents=True)
        for f in UCD:shutil.copyfile(Path('/usr/share/unicode')/f,path/f)
        if name=='fallback':
            # Exercise the general expansion route with a synthetic mapped pair.
            f=path/'UnicodeData.txt'
            s=f.read_text()
            marker='3400;<CJK Ideograph Extension A, First>;'
            assert s.count(marker)==1
            f.write_text(s.replace(marker+'Lo;',marker+'Nd;').replace(
                '4DBF;<CJK Ideograph Extension A, Last>;Lo;', '4DBF;<CJK Ideograph Extension A, Last>;Nd;'))
            assert marker+'Nd;' in f.read_text()
        data['unicode'][name]={f:sha(path/f) for f in UCD}
    manifest=E.parent/'12-profile-guided-improvement/data/corpus.csv'
    files=[row for row in csv.DictReader(manifest.open()) if row['group']=='first']
    assert len(files)==799
    for copy in ['one','two']:
        dest=W/copy/'src'
        for r in files:
            path=dest/r['path']
            path.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(OLD/'tree'/r['path'],path)
            assert sha(path)==r['sha']
        data['rg'][copy]=ident(dest)
    assert data['rg']['one']==data['rg']['two']
    data['rg']['queries']=RG_JOBS
    save(D/'inputs.json',data)
if __name__=='__main__':prepare()
