from score import *
def buildset(changed=False):
    output={}
    for k in keys:
        path=R/'src'/(k+'.'+assign[k][0])
        if changed and k.startswith('H'):path=R/'src'/(k+'v.S')
        key=k+'v'*changed
        t=time.perf_counter()
        info=build(key,path,'1' if changed else '3')
        info['seconds']=time.perf_counter()-t
        info['toolchain']=dict((t,sp.check_output([t,'--version'],text=True).splitlines()[0])
                     for t in ['ld','rustc','clang-19','gcc'])
        info['buildScript']=hashfile(R/'build.py')
        info['pads']={str(i):v for i,v in info['pads'].items()}
        output[key]=info
    return output
if __name__=='__main__':
    f=D/'manifest.json'
    m=cli.read(f) if f.exists() else {}
    for k,a in buildset('changed' in sys.argv).items():
        if k in m:assert a['pads']==m[k]['pads']
        else:m[k]=a
    cli.write(f,m)
