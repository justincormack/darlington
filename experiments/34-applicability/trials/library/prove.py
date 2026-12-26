import time
t=time.process_time()
from find import candidates,Path,json
from library import apply
sealed={
'east.larch.d':['larch.c','larch.a','maple.w','maple.y'],
'east.fir.d':['fir.c','fir.b','pine.r','pine.q'],
'north.batch.first':['batch.target','page.result','page.body','page.block'],
'west.gold.t':['gold.s','gold.b']
}
out={}
assert json.loads(Path('initial.json').read_text())==[s for s,p,i in candidates()]
for s,p,i in candidates():
    w=apply(s,p,i)
    if s in sealed:
        assert w is None
        w=apply(s,p,i,sealed[s])
        assert w
    if w:
        assert w==apply(s,*w)
        out[s]=w
    print(s,w)
assert len(out)==10
Path('final.json').write_text(json.dumps(out,indent=2))
print(time.process_time()-t,time.time()-float(Path('start.txt').read_text()))
