from common import *
def control(new):
    stage='policy' if new else 'flat'
    d=W/('new' if new else 'old')
    d.mkdir(exist_ok=True)
    setup(d,stage)
    text=(E/'control/Verify.in').read_text()
    full=(E/'control/overwrite.in').read_text().strip() if new else 'simp only [Bool.false_and, Bool.false_eq_true, ↓reduceIte]; exact ⟨_,rfl,ih _ _ _ hd fits o data⟩'
    (d/'Verify.lean').write_text(text.replace('FLAG',str(new).lower()).replace('FULL',full))
    for name in ['Engine','Laws','Verify']:
        if name!='Verify':shutil.copy(E/'control'/(name+'.lean'),d)
        p=lean(d,'-o',name+'.olean',name+'.lean')
        if p.returncode or p.stdout:print(p.stdout)
        assert p.returncode==0
    print(stage,'ok')
if __name__=='__main__':
    for i in [False,True]:control(i)
