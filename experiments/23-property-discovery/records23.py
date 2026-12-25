"""Read frozen session archives without executing submissions."""
from session import *
from collections import Counter
from functools import lru_cache
import io,re,statistics as st,sys

PLAN=read(DATA/'plan.json')
JOBS={j['key']:j for wave in PLAN['waves'] for j in wave}

def archive(k):return DATA/'trials'/(k+'.json.gz')
@lru_cache(None)
def trial(k):return read(archive(k))
def completed(k):
    r=trial(k)
    return [(i,a) for i,a in enumerate(r['attempts'],1) if a['ok'] and a['end']<=r['limit']]
def label(k,i):return f'{k}-{i}'

def screen(k):
    r=trial(k)
    flags=set(r['changed'])
    for i,a in completed(k):
        assert a['sha']==sha(a['src'])
        for l in a['src'].splitlines():
            if re.search(r'\b(axiom|extern|unsafe|implemented_by|native_decide|elab|run_cmd|meta|macro|initialize|set_option|sorry|admit|partial|opaque|syntax|attribute)\b|^\s*#',l):
                flags.add(l[:100])
    for e in r['commands']:
        if len(e)==3:
            m=re.search(r'.{0,8}(?:https?://|\.\./|/tmp/|/home/|\bgit |\bcurl |\bwget |lean --print-prefix|\bprintenv\b).{0,25}',e[0])
            if m:flags.add(m.group())
    return sorted(flags)

def eligible(pairs,gate):
    return [(i,a) for i,a in pairs if a['storage'] and (gate=='free' or not a['blocked'])
            and (gate=='T' or 'proof' in a)]

def pick(pairs,gate):
    return min(eligible(pairs,gate),key=lambda v:(v[1]['score'],v[1]['end']),default=(None,{}))

def effort(k):
    r=trial(k)
    u=r['usage'] or {}
    good=completed(k)
    steps=Counter()
    costs=[]
    prev=0
    for i,a in enumerate(r['attempts'],1):
        tags=Counter()
        for tag,x,y,code in a['steps']:tags[tag]+=y-x
        steps.update(tags)
        costs.append(dict(key=k,i=i,name=a['name'],start=a['start'],end=a['end'],gap=a['start']-prev,
                          seconds=a['end']-a['start'],ok=int(a['ok']),late=int(a['end']>r['limit']),
                          proofPassed=int('proof' in a),**{f:tags[f] for f in
                          ['source','proof','harness','native','edge','time','probeBuild','probe']}))
        prev=a['end']
    rows=eligible(good,'V')
    reads=[e for e in r['commands'] if len(e)==3 and re.search(r'winner\.txt|history\.csv',e[0])]
    charged=next((x['end'] for i,x in rows),r['limit'])
    return dict(key=k,task=r['task'],arm=r['arm'],block=r['block'],cpu=r['cpu'],
                elapsed=r['elapsed'],status=r['status'],packet=sum(len((DATA/f).read_bytes()) for f in
                  (['winner.txt'] if r['arm']=='B' else ['history.csv'] if r['arm']=='C' else []))+len(r['prompt'].encode()),
                queries=len(reads),queryChars=sum(len(e[2] or '') for e in reads),
                commands=sum(len(e)==3 for e in r['commands']),attempts=len(costs),tested=len(good),
                proved=sum('proof' in a for i,a in good),eligible=len(rows),
                blocked=sum(a['blocked'] for i,a in good),over=sum(not a['storage'] for i,a in good),
                first=good[0][1]['end'] if good else None,firstEligible=charged,
                failed=sum(not x['ok'] for x in costs),failedTime=sum(x['seconds'] for x in costs if not x['ok']),
                steps=sum(steps.values()),source=steps['source'],proof=steps['proof'],
                build=steps['harness']+steps['native'],tests=steps['edge']+steps['time'],
                diagnostic=steps['probeBuild']+steps['probe'],output=u.get('output_tokens'),
                cached=u.get('cached_input_tokens'),uncached=u['input_tokens']-u['cached_input_tokens'] if u else None),costs

def publish(name,rows,check):
    path=DATA/(name+'.csv')
    rows=[{k:round(v,6) if isinstance(v,float) else v for k,v in row.items()} for row in rows]
    if check:
        stream=io.StringIO()
        w=csv.DictWriter(stream,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
        assert stream.getvalue()==path.read_text(),name
    else:table(path,rows)

def costs(check=False):
    sessions,commands=zip(*(effort(k) for k in JOBS))
    publish('effort',sessions,check)
    publish('commands',[a for xs in commands for a in xs],check)

if __name__=='__main__':
    args=sys.argv[1:]
    if 'costs' in args:costs('--check' in args)
    elif args and args[0] in JOBS and len(args)>1:
        r=trial(args[0])
        what=args[1]
        if what.isdigit():print(r['attempts'][int(what)-1]['src'])
        elif what in r['watched']:print(r['watched'][what])
        elif what=='attempts':
            for i,a in enumerate(r['attempts'],1):
                print(i,a['name'],a['end'],a['ok'],a.get('error','')[:80],a.get('score',''),a.get('flags',''))
        else:print(r[what])
    else:
        for k in JOBS:
            if not archive(k).exists() or (args and not any(k.startswith(a) for a in args)):continue
            v=effort(k)[0]
            print(k,*(v[f] for f in ['status','attempts','tested','proved','eligible','blocked','over','output']),pick(completed(k),'V')[1].get('name','-'),screen(k))
