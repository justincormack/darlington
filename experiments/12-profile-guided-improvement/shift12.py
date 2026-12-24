from app_bolt import *


if __name__=='__main__':
    truth('shift_train')
    for a,src in [('Y','rg'),('Z','rg-C')]:
        build(a,src,'shift')
        check(binary(a),'shift_train')
    post('Z','shift')
    reset(folder('Ab2'))
    b=bolt(binary('Ar'),binary('Ab2'),['python3','app12.py','train','Ar','shift'])
    check(binary('Ab2'),'dev')
    record('app-Ab2',dict(base='Ar',training='shift',metrics=metrics(binary('Ab2')),**b))
