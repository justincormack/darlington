"""Run the same published-record audit on the fresh build and check both file controls."""
import tempfile
from copies import stats,summarize,table
from prepare import *
def audit():
    rep=D.parent/'repeat'
    with tempfile.TemporaryDirectory() as t:
        tmp=Path(t)
        for name in ('14-software-evolution','15-conditional-evolution'):
            (tmp/name).symlink_to(D.parent.parent/name,target_is_directory=True)
        folder=tmp/'16-switching'
        shutil.copytree(rep,folder/'data')
        for name in ('inputs','discovery','pilot','schedule'):
            shutil.copy(D/(name+'.json'),folder/'data')
        for script in D.parent.glob('*.py'):shutil.copy(script,folder)
        sp.run([sys.executable,'audit16.py'],cwd=folder,check=True)
        evidence=load(D/'cross.json')['executables']
        for a in 'RM':
            assert evidence['first'+a][0]==load(record(15,a))['sha']
            assert evidence['repeat'+a][0]==load(rep/'builds'/f'15-{a}.json')['sha']
            assert evidence['repeat'+a][1]==evidence['first'+a][1]
        table(tmp,'cross','key build files R_ms M_ms F_ms M_R F_R R_minor M_minor F_minor major',summarize('cross'))
        table(tmp,'copies','copy R_ms F_ms second median fourteenth',stats())
        for name in ['copies.csv','cross.csv']:
            assert (tmp/name).read_bytes()==(D/name).read_bytes()
    print('Repeat and both crossed-file tables agree.')
if __name__=='__main__':audit()
