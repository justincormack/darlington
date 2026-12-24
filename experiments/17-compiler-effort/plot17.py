"""Plot the primary comparisons before any optional O2 rescan."""
from score import *
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.ticker import PercentFormatter
matplotlib.rcParams.update({'svg.hashsalt':'darlington17','svg.fonttype':'none','font.family':'DejaVu Sans',
    'font.size':10,'text.color':'#163345','axes.labelcolor':'#163345',
    'xtick.color':'#385365','ytick.color':'#385365','axes.spines.top':False,
    'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#bdcbd0'})
def plot():
    colors=['#50647d','#06796d','#b2450f']
    fig,axes=plt.subplots(2,3,figsize=(12,7.6),gridspec_kw={'height_ratios':[1.3,1]})
    fig.subplots_adjust(left=.093,right=.97,bottom=.155,top=.744,hspace=.37,wspace=.32)
    fig.text(.043,.937,'Can a cheaper build meet the runtime target?',size=20,weight='bold')
    fig.text(.045,.89,'Clean source state    /    Lower is better    /    Dashed line marks the 105% runtime ceiling',size=11)
    t=read(D/'main-target.csv')
    b=read(D/'compile.csv')
    for j,(a,name) in enumerate([('grid','Activity grid'),('rg','ripgrep'),('unicode','Unicode tables')]):
        ax,bar=axes[:,j]
        ax.set_title(name,loc='left',weight='bold',pad=11)
        for g in (bar,ax):
            g.set_axisbelow(True)
            g.grid(axis='y',color='#e0e8eb')
            g.set_xticks(range(3),['O1','Release','ThinLTO'])
            g.set_xlim(-.42,2.42)
        ax.axhline(105,ls='--',color='#7c8796',lw=1.4)
        ax.yaxis.set_major_formatter(PercentFormatter(100))
        for i,(v,label,c) in enumerate(zip('OID',['Original','Direct improvement','Derived'],colors)):
            def row(rows,p,m):
                return next(r for r in rows if (r['app'],r['source'],r['profile'],r['mode'])==(a,v,p,m))
            x=np.arange(3)
            vals=np.array([[100*float(row(t,p,'clean')[k]) for p in BASIC] for k in ['second','median','eighth']])
            ax.plot(x,vals[1],marker=['o','s','^'][i],label=label,c=c,lw=2.2,ms=7)
            ax.vlines(x,vals[0],vals[2],lw=1,color=c,alpha=.8)
            charges=[sum(float(row(b,p,m)['charged_ms']) for m in STATES)/1e3 for p in BASIC]
            bar.bar(x+.232*(i-1),charges,.209,color=c)
        ax.margins(y=.14)
        ax.set_ylim(bottom=min(ax.get_ylim()[0],90),top=max(ax.get_ylim()[1],110))
        if not j:
            ax.set_ylabel('Runtime vs original release')
            bar.set_ylabel('Build and edit total (s)')
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc='upper left',bbox_to_anchor=(.035,.865),ncol=3,frameon=False)
    fig.text(.045,.066,'Top panels show paired medians and second-to-eighth ranges over nine rounds. Each application has its own scale.',size=10)
    fig.text(.045,.037,'Bottom panels sum median wall times for a clean build and two warm edits, including replay costs for the derived source.',size=10)
    path=E/'effort.svg'
    fig.savefig(path,metadata={'Date':None})
    path.write_text('\n'.join(line.rstrip() for line in path.read_text().splitlines())+'\n')
    plt.close(fig)
if __name__=='__main__':plot()
