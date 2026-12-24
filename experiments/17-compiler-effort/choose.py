"""Select within a source, then across sources. Preserve unresolved close calls."""
from score import *
def failures(rows):
    return [app for app in APPS if any(not any(x['pass']=='1' for x in rows if
            (x['app'],x['mode'],x['profile'])==(app,m,'cheap')) for m in STATES)]
def decide(out):
    prior(out)
    scoring(out)
    observations=read(out/'main-target.csv')
    rescue=failures(observations)
    profiles={a:BASIC+(['middle'] if a in rescue else []) for a in APPS}
    if rescue:
        scoring(out,rescue,'bridge',BASIC+['middle'])
        observations=[r for r in observations if r['app'] not in rescue]+read(out/'bridge-target.csv')
    prices=compilation(out,profiles)
    winners=[]
    robust=[]
    for app in APPS:
        for strict in ['pass','strict']:
            for source in ['O','I','D','all']:
                options={}
                for mode in STATES:
                    possible=[r for r in observations if r['app']==app and r['mode']==mode and
                              (source=='all' or r['source']==source)]
                    def label(r):return r['source']+'-'+r['profile']
                    def cost(r):return prices[app,label(r),mode][1]
                    eligible=sorted([r for r in possible if int(r[strict])],key=cost)
                    options[mode]={label(r):cost(r) for r in eligible}
                    base=prices[app,'O-release',mode][1]
                    line=[app,mode,strict,source,len(eligible)]
                    if eligible:
                        r=eligible[0]
                        line.extend([label(r),cost(r),float(r['median']),100*(1-cost(r)/base),
                                     cost(eligible[1])-cost(r) if len(eligible)>1 else '-'])
                    else:line+=['-']*5
                    winners.append(line)
                # Require a single implementation and pipeline to qualify at every state.
                same=set.intersection(*(set(x) for x in options.values()))
                choices=sorted((sum(d[k] for d in options.values()),k) for k in same)
                base=sum(prices[app,'O-release',m][1] for m in STATES)
                robust.append([app,strict,source,len(same),choices[0][1] if same else '-',
                   choices[0][0] if same else '-',100*(1-choices[0][0]/base) if same else '-'])
    table(out,'choices','app mode criterion source eligible choice charge_ms runtime_ratio saved_pct next_ms',winners)
    table(out,'retained','app criterion source eligible choice total_ms saved_pct',robust)
    return profiles
if __name__=='__main__':print(decide(D))
