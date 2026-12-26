"""Direct choices for four caller modules, checked against their producers."""
import sys
import json
from pathlib import Path
sys.path.insert(0, '..')
from solution import definitions, LARGE_PACK_WORDS

# module, caller, local, primitive, data local, profile, argument path
sites = [
 ('east','larch','f','update','b',2,'larch.e'),
 ('north','summary','total','update','values',2,'summary.range'),
 ('east','alder','c','pack','a',0,'alder.b maple.w maple.y'),
 ('east','alder','e','update','a',0,'alder.d pine.r pine.q'),
 ('east','fir','d','update','a',0,'fir.c fir.b pine.r pine.q'),
 ('north','batch','first','pack','items',0,'batch.target page.result page.body page.block'),
 ('north','rollup','current','update','sample',0,'rollup.positions column.result column.indices'),
 ('west','blue','d','pack','a',0,'blue.c'),
 ('west','green','t','update','x',0,'green.s'),
 ('east','larch','d','pack','b',2,'larch.c larch.a maple.w maple.y'),
 ('north','batch','second','pack','records',2,'batch.area batch.reserve'),
 ('west','gold','t','pack','a',2,'gold.s gold.b'),
]

def choose(module, caller, local, primitive, data, profile, route):
    chain = route.split()
    env = definitions(module,caller)
    if env.get(data) != ['data',profile]:
        return
    expr = env.get(local,[])
    if expr[:1] == ['call']:
        kernel = env.get(expr[1],[])
        if kernel[:1] == ['id']:
            kernel = env.get(kernel[1],[])
        if kernel != ['kernel', primitive]:
            return
        expr = [primitive,*expr[2:]]
    if expr[:2] != [primitive,data] or len(expr)!=3:
        return
    expected = caller+'.'+expr[2]
    offset = 0
    for index, actual in enumerate(chain):
        if expected != actual:
            return
        fn, var = actual.split('.')
        rhs = definitions(module,fn).get(var,[])
        if index == len(chain)-1:
            if primitive == 'pack':
                if len(rhs)!=3 or rhs[0]!='arena' or rhs[2]!=1 or rhs[1]-offset < LARGE_PACK_WORDS:
                    return
            elif rhs != (['span'] if profile==2 else ['stride',16]):
                return
            return [primitive,profile,chain]
        if rhs[:1] == ['get']:
            helper = module.get(rhs[1],[])
            if not helper:
                return
            expected = rhs[1]+'.'+helper[-1][0]
        elif rhs and rhs[0] in ('seal','cut','id'):
            expected = fn+'.'+rhs[1]
            if rhs[0]=='cut':
                if rhs[2]<0:
                    return
                offset += rhs[2]
        else:
            return

def solve(name,module):
    choices = {}
    for target,*site in sites:
        if name == target:
            choice = choose(module,*site)
            if choice:
                choices['.'.join([name,*site[:2]])] = choice
    return choices

def load(name):
    return json.loads(Path(f'../../../corpus/{name}.json').read_text())

if __name__ == '__main__':
    output = {}
    for name in ['east','north','south','west']:
        output.update(solve(name,load(name)))
    print(json.dumps(output,indent=2))
