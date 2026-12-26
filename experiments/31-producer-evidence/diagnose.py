"""Post-exposure probes only. Do not change the archived checker or any score."""
from score import *
def experiment(fix):
    src=(R/'check.py').read_text()
    inference=(R/'infer.py').read_text().replace('from check import *','')
    if fix=='scaled':
        inference=inference.replace('if k>1:',"if k>1:base.append(f'(m-i)//{k//2}')\n        if k>1:")
    elif fix=='nop':
        inference=inference.replace('        r,w=p.regs_access()',"""        if p.mnemonic=='nop':
            uses[a]=defs[a]=set()
            continue
        r,w=p.regs_access()""")
    elif fix=='scalar':
        # Limit extensions to observed JE/TEST low-byte mask idioms and edges to RET.
        src=src.replace('if j<=a}',"if j<=a and code[j].mnemonic!='ret'}")
        src=src.replace('self.prefix(0)==0]', 'self.prefix(0)==0]+[z.And(self.saved(r)>=0,self.saved(r)<U) for r in SAVED]')
        src=src.replace("        if mn=='nop':return", """        if mn=='test' and p.op_str in ('sil, 1','sil, 4','cl, 1'):
            r='rsi' if p.op_str.startswith('sil') else 'rcx'
            v=self.r[r]
            assert not isinstance(v,tuple)
            self.zero=div(v,ops[1].imm)%2==0
            self.cf=False
            return [(end,True)]
        if mn=='nop':return""")
    ns={'__name__':'diagnostic'}
    exec(src+'\n'+inference,ns)
    return ns

def run():
    out={}
    for f,group in [('scaled',['H3','H3v']),('nop',['P1','P1v','R1v']),('scalar',['P2','P2v','R3v'])]:
        ns=experiment(f)
        for k in group:
            for pad in [0,32]:
                c=decode(W/k/f'{pad}.so')
                if f=='scalar':
                    for r in 'BD':
                        h=json.loads(index(f'jobs/{k}{r}.json.gz')['watched']['map.json'])
                        h.pop('8',None)
                        out[f'{k}.{r}.{pad}']=measure(lambda:ns['validate'](c,'pair',h))
                else:out[f'{k}.{pad}']=measure(lambda:ns['trial'](c,'pair',[]))
    for k,a in out.items():print(k,a.get('reason','ok'),round(a['wall'],3))
    return out
if __name__=='__main__':
    d=run()
    if 'write' in sys.argv:cli.write(D/'diagnostic.json.gz',d)
