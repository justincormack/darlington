"""Summarise specific calls in the executables represented by the records."""
from build13 import *
import csv

def inspect(arms):
    sites=[];counts=[]
    for a in arms:
        assert sha(W/a)==load('build-'+a)['sha']
        nm=cmd('nm','-CS',W/a)
        symbols={}
        for l in nm.splitlines():
            m=re.match(r'^(\w+) (\w+) [tT] (.*)',l)
            if m:symbols[m[3]]=(m[1],int(m[2],16))
        for name,(addr,n) in symbols.items():
            if (name=='<session::Session>::flush' or
                name.startswith('<server::workers::worker::Worker<') and name.endswith('::read') or
                name.startswith('std::sys::backtrace::__rust_begin_short_backtrace::<<server::workers::Workers<')):
                code=cmd('objdump','-Cd','--no-show-raw-insn','--start-address=0x'+addr,
                         '--stop-address='+hex(int(addr,16)+n),W/a)
                ops=re.findall(r'^\s*(\w+):\s+(\S+)\s*(.*)$',code,re.M)
                sites.append([a,name,addr,n,sum(op=='call' for _,op,_ in ops),
                              ' '.join(ip for ip,op,args in ops if op=='call' and
                                '<session::Session>::flush' in args)])
        if (W/(a+'.counts')).exists():
            full=(W/(a+'.counts')).read_text()
            for name,c in re.findall(r'^  (\S+):\n    Hash: .*\n    Counters: .*\n    Block counts: \[(.*)\]',full,re.M):
                if re.search(r'6worker.*6Worker.*4readCs|7session.*7Session5flush',name):
                    counts.append([a,name,c])
    for name,header,rows in [('linked',['arm','symbol','address','bytes','calls','session_flush'],sites),
                             ('profile',['arm','function','blocks'],counts)]:
        with (D/(name+'.csv')).open('w') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(header);w.writerows(rows)


if __name__=='__main__':inspect(sys.argv[1:])
