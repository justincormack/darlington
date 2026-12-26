"""Post-score ablation. Vary alias matching and opening seals separately."""
from rules import MAIN, Module, links, load
from replay import pipeline, timed
import json, statistics

class Flexible(Module):
    def discover(self):
        # Retain literal kernel prefilter and follow local identity chains.
        for f, body in self.code.items():
            for n, op, *args in body:
                if op == 'call':
                    producer = self.env[f+'.'+args[0]]
                    while producer[0]=='id':
                        producer=self.env[f+'.'+producer[1]]
                    if producer[0]=='kernel':
                        yield self.name+'.'+f+'.'+n
                elif op in ('pack','update'):
                    yield self.name+'.'+f+'.'+n

if __name__ == '__main__':
    import replay, os
    os.sched_setaffinity(0,{2})
    replay.builds=links()
    results=[]
    for aliases in (False,True):
        for open_seals in (False,True):
            cls = Flexible if aliases else Module
            modules={n:cls(n) for n in MAIN}
            if open_seals:
                # Change only inference, leaving original SSA for the checker.
                for m in modules.values():
                    engine=Module(m.name,m.code)
                    for key,expr in engine.env.items():
                        if expr[0]=='seal':
                            engine.env[key]=['id',*expr[1:]]
                    m.infer=engine.infer
            fn=lambda:pipeline(modules,None,None)
            candidates,out=fn()
            checked={k for k,_,_ in out}
            assert checked <= load('data/witnesses.json').keys()
            targets=set(load('score/targets.json'))
            samples=timed(fn)
            print(aliases,open_seals,len(checked),len(checked & targets),statistics.median(samples))
            results.append([aliases,open_seals,candidates,sorted(checked),sorted(targets-checked),samples])
    open('data/ablation.json','w').write(json.dumps(results,indent=1)+'\n')
