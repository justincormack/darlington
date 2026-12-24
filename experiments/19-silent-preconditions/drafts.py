"""Secondary analysis of the three superseded edits. Leave primary scores intact."""
from revisions import *

def assess():
    results={}
    for r,j,body in intermediates():
        k,t=r['id'],r['task']
        name=f'{k}-draft{j+1}'
        record=build(t,name,body)
        assert record['passed']==132
        record['obs']=measure(name)
        assert record['obs']==load(D/'grades'/(k+'.json'))['obs']
        results[name]=record
    save(D/'drafts.json',results)

if __name__=='__main__':assess()
