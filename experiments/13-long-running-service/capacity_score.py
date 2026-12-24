from score13 import *

def capacity():
    rows=[]
    for mode,rates in [('ordinary',[160000,192000,224000,256000]),('large',[128000,160000,192000])]:
        for rate in rates:
            for a in 'ABNP':
                r=load(f'capacity-{mode}-{rate}-{a}')
                assert r['sha']==load('build-'+a)['sha']
                assert (r['arm'],r['mode'],r['rate'],r['seed'])==(a,mode,rate,501)
                if 'timeout' in r:
                    rows.append([mode,rate,a,'timeout',*['-']*8])
                    continue
                assert (r['secs'],r['clients'])==(3,4)
                rows.append([mode,rate,a,'complete',r['latency'][2],r['lag'][2],r['max_pending'],
                             r['drain_us'],r['late'],round(r['completed']/3,1),
                             round((rate*3-r['late'])/3,1),r['cpu_ns']])
    save('capacity-score','mode rate arm status p99 lag99 pending drain_us late complete_s ontime_s cpu_ns',rows)

if __name__=='__main__':capacity()
