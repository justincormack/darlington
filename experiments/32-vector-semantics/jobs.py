from kit import *
directions={
'I':"""Use direct reasoning per implementation. Write explicit per-register reasoning for permutations (list derived lanes), XOR contributions, reduction mathematics and continuation. You may reuse your own lemmas or automate in derive.py. Include the actual evidence in proof.""",
'R':"""Implement reusable symbolic interpretation of the vector operations in derive.py (not pattern matching one whole worker). Run it to generate supporting evidence on the listed loops. Explicitly account for lane origins and all accumulator terms. Include proof and output in answer.json; address/control reasoning can be manual. Save the reusable interpreter. Only claim group when supported by your interpreter.""",
'V':"""Propose certificates for an independent kernel which will replay exact operands and scalar updates, and check the nibble-popcount identity. No need to implement interpreter or repeat its verified arithmetic. Provide explicit complete header maps, premises and brief mathematical justification incl any residual obligations. For group include "steps", ordered list of every [decimal offset,mnemonic,destination operand] from header through back branch inclusive. Destination here means first operand string stripped before first comma (including jump target). Include "edges", list of [offset of each vpsadbw, source vector register holding byte counts] in order. Use derive.py to generate lists. The evaluator independently checks the trace including actual immediates and live bindings."""}
def packet(k):
    a,b,mode=cli.read(D/'regions.json')[k]
    return dict(start=a,end=b,mode=mode)
def job(item):
    who,stage,prev,ks,cap=item
    key=who+'-'+stage
    target=D/'jobs'/(key+'.json.gz')
    assert not target.exists()
    with tempfile.TemporaryDirectory() as t:
        d=Path(t)
        for k in ks:
            (d/(k+'.json')).write_text('[\n'+',\n'.join(json.dumps(x) for x in listing(path(k)))+'\n]\n')
        cli.write(d/'cases.json',{k:packet(k) for k in ks})
        if prev:
            old=cli.read(D/'jobs'/f'{who}-{prev}.json.gz')['watched']
            for f,v in old.items():(d/('prior.json' if f=='answer.json' else f)).write_text(v)
        prompt=(R/'task.md').read_text()+f'\nBudget {cap}s. '+directions[who[0]]
        if prev:prompt+=' Your own previous record prior.json and any derive.py are available. Adapt these for the new cases only. Retain reusable code, including case-specific facts embedded in your own prior scripts.'
        q=cli.session(d,key,prompt,(int(who[1])-1)*2+'IRV'.index(who[0])%2,cap,['answer.json','derive.py'])
        cli.write(target,q)
        print(key,round(q['elapsed'],2),q['status'],list(q['watched']),flush=True)
def launch(stage,prev,ks,cap):
    order=[a+str(i+1) for i,s in enumerate(['IRV','RVI','VIR']) for a in s]
    with cf.ThreadPoolExecutor(6) as pool:list(pool.map(job,[(j,stage,prev,ks,cap) for j in order]))
if __name__=='__main__':launch(sys.argv[1],None if sys.argv[2]=='-' else sys.argv[2],sys.argv[4:],int(sys.argv[3]))
