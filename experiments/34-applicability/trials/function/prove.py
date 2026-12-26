from time import process_time
begin=process_time()
import json
from find import sites
from library import apply
manual={
    'east.larch.d':['larch.c','larch.a','maple.w','maple.y'],
    'east.fir.d':['fir.c','fir.b','pine.r','pine.q'],
    'west.gold.t':['gold.s','gold.b'],
    'north.batch.first':['batch.target','page.result','page.body','page.block'],
}
result={}
for site in json.load(open('initial.json')):
    op,p=sites[site]
    witness=apply(site,op,p,manual.get(site))
    print(site,witness)
    if witness is not None:
        result[site]=witness
print(process_time()-begin)
assert len(result)==10
assert all(apply(site,*witness)==witness for site,witness in result.items())
with open('final.json','x') as out:
    json.dump(result,out,indent=2)
print(process_time()-begin)
