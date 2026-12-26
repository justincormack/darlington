"""Private additional tests beyond the public boundary suite."""
from context27 import *

def extra(d,t,repair):
    text=(ROOT/'driver.c').read_text()
    start=text.index('int main(')
    text=text[:start]+'''int main(void) {
        for(int n=0;n<=80;n++){
            for(int o=-1;o<=2;o++)
                trial(0,(n+o+7)%6,n,5+n%33,o,1,911+n*17);
        }
        for(int k=0;k<6;k++){
            trial(0,k,0,8192,-1,1,981+k);
            trial(0,k,1,8192,2,1,1001+k);
            trial(0,k,8191,8191,-1,1,1030+k);
            trial(0,k,8192,0,3,1,1050+k);
        }
#ifdef COMPACT
        for(int delta=0;delta<=9;delta++)
            trial(0,delta%6,131072-delta,0,-1,1,1523+delta);
#endif
        return 0;
    }
'''
    text=text.replace('0xa7','0x5c')
    (d/'hidden.c').write_text(text)
    run(d,'cc','-no-pie','-O3','-march=x86-64-v3','-D'+t.upper(),'-DODD='+str(int(not repair)),
        'hidden.c','kernel.o','abi.o','-o','hidden')
    run(d,'./hidden')
    return sha((d/'hidden').read_bytes())
