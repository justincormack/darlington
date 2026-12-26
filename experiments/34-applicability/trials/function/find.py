import json
from time import process_time
start = process_time()
sites = {}
for fn in json.load(open('input.json')):
    m, f = fn.split('.')
    values = {}
    for name, op, *args in json.load(open(f'../../corpus/{m}.json'))[f]:
        if op == 'id':
            values[name] = values.get(args[0])
        elif op in ('kernel','data'):
            values[name] = args[0]
        else:
            if op == 'call':
                op = values[args.pop(0)]
            if op in ('pack','update'):
                p = values[args[0]]
                if p == 0 or (op=='pack' and p==2):
                    sites[f'{fn}.{name}'] = (op,p)
if __name__=='__main__':
    json.dump(list(sites),open('initial.json','x'),indent=2)
    print(sites, process_time()-start)
