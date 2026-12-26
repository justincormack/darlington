from score import *
items=[]
for name in ['first','second']:
    for k,results in index(name+'.json.gz').items():
        maps={digest(v['headers']):v['headers'] for v in results.values() if v['ok']}
        for h in maps.values():
            for p in [0,32]:items.append(dict(key=k,op=op(k),headers=h,pad=p))
cli.write(D/'trace-input.json',items)
