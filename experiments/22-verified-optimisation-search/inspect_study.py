"""Inspect archived, untrusted work records without executing submissions."""
import re
from launch import read, schedule, archive
from common import digest


def ids(match=False):
    return [j['id'] for wave in schedule() for j in wave if (j['task']=='match')==match]


def attempts(r):
    return [(i,a) for i,a in enumerate(r['attempts'],1) if a['ok'] and a['end']<=r['limit']]


def screen(r):
    flags=set()
    if r['changed']:
        flags.add('changed '+str(r['changed']))
    for _,a in attempts(r):
        assert digest(a['src']) == a['sha']
        for l in a['src'].splitlines():
            if re.search(r'\b(axiom|extern|unsafe|implemented_by|native_decide|elab|run_cmd|meta|macro|initialize|set_option|sorry|admit|partial|opaque|syntax)\b|^\s*#',l):
                flags.add(l[:100])
    for e in r['commands']:
        if len(e)==3:
            m=re.search(r'.{0,10}(?:https?://|\.\./|/tmp/|/home/|\bgit |\bcurl |\bwget |lean --print-prefix).{0,22}',e[0])
            if m:flags.add(m.group())
    return sorted(flags)


def show(k,mode):
    r=read(k)
    if mode=='list':
        print(k,round(r['elapsed'],1),r['timeout'],screen(r))
        for i,a in enumerate(r['attempts'],1):
            print(i,round(a['end'],1),a['name'],a['route'],'V' if a.get('proof') else '-',
                  'ok' if a['ok'] else a['error'][:85], round(a.get('score',0)))
    elif mode=='events':
        for e in r['commands']:
            print(*e,sep='\n')
    elif mode=='prompt':
        print(r['prompt'])
    elif mode in r['watched']:
        for t,src in r['watched'][mode]:print(t,src)
    else:print(r['attempts'][int(mode)-1]['src'])


if __name__=='__main__':
    import sys
    if len(sys.argv)>1:show(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else 'list')
    else:
        for k in ids()+ids(True):
            if archive(k).exists():
                r=read(k)
                print(k,len(attempts(r)),screen(r))
