"""Separate reruns of two interference-sensitive observations, preserving both."""
from resume13 import quiet, collect
from score13 import trial,summary,FIELDS,save

def check():
    rows=[]
    for tag,a,secs,seed,mode in [('history','N',9,2009,'shift'),('long','A',90,4101,'ordinary')]:
        for d in [tag,'repeat']:
            r,h,n=trial(d,a,seed,mode)
            if tag==d:
                original=r
            else:
                for k in ['arm','mode','sha','driver','rate','workers','clients','secs','seed']:
                    assert original[k]==r[k]
            rows.append([d,a,seed,*[round(float(x),3) for x in summary(r)]])
    save('repeat-score','tag arm seed '+' '.join(FIELDS),rows)

if __name__=='__main__':
    import sys
    if '--analyse' not in sys.argv:
        quiet()
        collect('repeat','N',128000,9,2009,'shift')
        quiet()
        collect('repeat','A',128000,90,4101,'ordinary')
    check()
