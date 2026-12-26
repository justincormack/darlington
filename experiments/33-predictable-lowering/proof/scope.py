"""One extra masked audit of the checker additions, independent of submissions."""
from jobs import *
def run():
    fs={p.name:p.read_text() for p in (R/'deliver.py',R/'Shuffle.lean',K/'Pop32.lean',R/'diagnostic.py')}
    cases={}
    for i,k in enumerate(('BI','BH','BE')):
        a=read('cases/'+k)
        cases[i]=dict(proof=a['cert'],region=a['region'],listing=present(a['decoded'][0][1]),
            map=read('diagnostic/'+k+'0')['record']['header'])
    fs['cases.json']=json.dumps(cases,indent=1)
    msg="""Audit only the supplied files in this directory. No outside files, changes to inputs, network or agents. 110s from origin (time.monotonic). Report in scope.txt. Review the Shuffle33 addition to the already audited Pop32 byte model, the instantiated binding and statement for each case, and the residual obligations for the additional E32 scalar diagnostic (variable s is absolute start word, x address of word s, i relative offset, m count, <=8192 total words). Check each actual low-index shuffle, table and operand against listing and give flaws or gaps. Distinguish scope from mathematical validity. Prioritize checker binding code and all three applications. Record rough seconds per obligation. Do not claim full correspondence. Save by deadline."""
    session('review/scope',fs,msg,110,'scope.txt')
if __name__=='__main__':
    while len(list((D/'review').glob('*.gz')))<2:time.sleep(1)
    run()
