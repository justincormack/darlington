"""Read one recorded session. Does not execute any archived commands."""
from grade import *
def show(k,part,index):
    r,x=observations(k)
    if part=='source':print(x['sources'][index],end='')
    elif part=='events':
        for event in x['events']:
            if len(event)==1:print(event[0])
            else:
                cmd,status,output=event
                print(f'$ {cmd}\nexit {status}\n{output}')
    elif part=='check':print(json.dumps(grades(k)[index],ensure_ascii=False,indent=2))
    else:
        for i,(dt,h) in enumerate(r['snapshots'],1):
            print(i,dt,h)
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('id')
    p.add_argument('part',choices=['source','events','check','times'])
    p.add_argument('draft',type=int,nargs='?',help='draft number starting at one, defaults to last')
    a=p.parse_args()
    show(a.id,a.part,a.draft-1 if a.draft else -1)
