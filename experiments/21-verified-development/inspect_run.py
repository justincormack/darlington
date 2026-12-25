"""Read source and observable actions without executing any submission."""
from grade import *
def screen(r):
    flags=set()
    if r['changed']:flags.add('packet changed')
    for _,text in r['drafts']:
        if err:=review(text):flags.add(err)
        for line in text.splitlines():
            if re.search(r'\b(axiom|extern|unsafe|implemented_by|native_decide|elab|run_cmd|meta|macro|initialize|set_option|sorry|admit|partial)\b|^(?:#|@\[)',line):
                flags.add(line[:110])
    for e in r['events']:
        if len(e)==3:
            m=re.search(r'.{0,12}(?:https?://|\.\./|/tmp/|/home/|\bgit |\bcurl |\bwget |lean --print-prefix).{0,22}',e[0])
            if m:flags.add(m.group())
    return sorted(flags)
def ids():
    return [j['id'] for w in load(D/'freeze.json')['waves'] for j in w]
def inspect(k,what,index):
    r=readrun(k)
    if what=='source':print(r['drafts'][index][1],end='')
    elif what=='events':
        for e in r['events']:
            if len(e)==3:print('$ '+e[0]+'\nexit '+str(e[1])+'\n'+e[2])
            else:print(e[0])
    elif what=='check':print(json.dumps(grades(k)[index],indent=2,ensure_ascii=False))
    elif what=='forecast':print(r['forecast'])
    elif what=='packet':print(r['prompt'],r['initial'])
    elif what=='screen':print(k,screen(r))
    else:
        print(k,round(r['elapsed'],1),r['timeout'],[round(x[0],2) for x in r['drafts']],screen(r))
if __name__=='__main__':
    inspect(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else 'times',int(sys.argv[3])-1 if len(sys.argv)>3 else -1)
