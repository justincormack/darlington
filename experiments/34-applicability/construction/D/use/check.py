from apply import sites, load, solve, LARGE_PACK_WORDS
from copy import deepcopy

for name, *site in sites:
    caller, local, primitive, data, profile, route = site
    module = load(name)
    key = f'{name}.{caller}.{local}'
    assert solve(name,module)[key] == [primitive, profile, route.split()]
    def mutate(path, new):
        copy = deepcopy(module)
        fn, var = path.split('.')
        stmt = next(stmt for stmt in copy[fn] if stmt[0]==var)
        stmt[1:] = new
        assert key not in solve(name, copy)
    producer = route.split()[-1]
    if primitive == 'pack':
        mutate(producer, ['arena', 40000, 0])
        mutate(producer, ['arena', LARGE_PACK_WORDS-1, 1])
    else:
        mutate(producer, ['repeat'])
    mutate(caller+'.'+data, ['data', 1])
    call = next(stmt for stmt in module[caller] if stmt[0]==local)
    if call[1]=='call':
        mutate(caller+'.'+call[2], ['kernel','hash'])
assert solve('south',load('south')) == {}
print('passed for',len(sites),'sites')

for name, fn, var, step, keys in [
    ('east', 'maple', 'w', 4, ['east.alder.c', 'east.larch.d']),
    ('north', 'page', 'body', 32, ['north.batch.first']),
    ('north', 'batch', 'area', 4096, ['north.batch.second']),
]:
    module = load(name)
    cut = next(stmt for stmt in module[fn] if stmt[0] == var)
    original = next(stmt for stmt in module[fn] if stmt[0] == cut[2])
    assert cut[3] == step
    cut[3] = original[2] - LARGE_PACK_WORDS
    assert all(key in solve(name, module) for key in keys)
    cut[3] += 1
    assert all(key not in solve(name, module) for key in keys)
print('passed cut boundary tests')
