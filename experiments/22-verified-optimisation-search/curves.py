"""Measured reserve quality and search diversity at frozen elapsed-time checkpoints."""
import csv, sys
from matplotlib.ticker import NullLocator
import statistics as st
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from common import DATA,ROOT
from tickets import STEPS


def draw():
    with (DATA/'checkpoints.csv').open() as f:
        rows=list(csv.DictReader(f))
    mpl.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'search22',
                         'font.family':'DejaVu Sans','text.color':'#132c3e',
                         'xtick.color':'#425769','ytick.color':'#425769'})
    colors=['#214d9c','#b3491d','#008065','#713992']
    titles=['A   Individual','B   Selective','C   Family','D   Hybrid']
    fig,axes=plt.subplots(2,3,figsize=(13.3,7.6),gridspec_kw={'width_ratios':[1,1,1]})
    fig.subplots_adjust(top=.78,bottom=.13,left=.082,right=.977,hspace=.45,wspace=.28)
    fig.text(.06,.935,'How far did five minutes of search get?',size=19,weight='bold')
    fig.text(.06,.89,'Each point is the median of three searches. Lower time ratios are better.',size=11)
    fig.legend(handles=[Line2D([0],[0],color=c,lw=2,marker=m,label=t)
                       for c,t,m in zip(colors,titles,'os^D')],
               loc='upper right',bbox_to_anchor=(.985,.97),ncol=2,frameon=False)
    for j,task in enumerate(['compact','fifo']):
        data=[r for r in rows if r['task']==task]
        for col,(gate,title) in enumerate([('T','Tested · reserve time ratio'),
                                           ('V','Verified · reserve time ratio'),
                                           ('V','Distinct verified workers')]):
            ax=axes[j,col]
            ax.set_title(title,fontsize=11,loc='left',weight='bold',pad=12)
            if col==0:ax.set_ylabel(['Compaction','Queue'][j],size=13,weight='bold',labelpad=9)
            if col!=2:ax.axhline(1,color='#687a88',ls='--',lw=1)
            for idx,a in enumerate('ABCD'):
                vs=[]
                for t in STEPS:
                    vals=[r for r in data if r['point']==str(t) and r['arm']==a and r['gate']==gate]
                    assert len(vals)==3
                    key='distinct' if col==2 else 'median'
                    metric=[float(v[key]) for v in vals if v[key]]
                    vs.append(st.median(metric) if len(metric)==3 else float('nan'))
                ax.plot(STEPS,vs,marker='os^D'[idx],color=colors[idx],ms=5,lw=1.8)
            ax.set_xticks(STEPS)
            if col==2:ax.set_ylim(bottom=0)
            elif j==1:queue_scale(ax)
            ax.tick_params(length=0,labelsize=9,pad=6)
            ax.spines[:].set_visible(False)
            ax.grid(axis='y',color='#dce3e8',lw=.7)
            ax.set_axisbelow(True)
    fig.text(.08,.051,'Elapsed seconds from task reveal. Ratios use the nominated workers. Lines start when all three runs have a result. Dashed line = reference time.',size=10)
    p=ROOT/'search.svg'
    fig.savefig(p,metadata={'Date':None})
    p.write_text(''.join(l.rstrip()+'\n' for l in p.read_text().splitlines()))
    if len(sys.argv)>1:fig.savefig(sys.argv[1],dpi=90)


    individual(rows,colors,titles)


def queue_scale(ax):
    ax.set_yscale('log')
    ticks=[0.5,0.75,1,1.5,2,3,4,6]
    ax.set_yticks(ticks,labels=[f'{x:g}' for x in ticks])
    ax.yaxis.set_minor_locator(NullLocator())
    ax.set_ylim(.45,6.4)


def individual(rows,colors,titles):
    with (DATA/'matched.csv').open() as f:matched=list(csv.DictReader(f))
    fig,axes=plt.subplots(3,3,figsize=(13.3,9.2))
    fig.subplots_adjust(top=.83,bottom=.1,left=.08,right=.975,hspace=.43,wspace=.19)
    fig.text(.057,.94,'Individual searches and proof trials',size=19,weight='bold')
    fig.text(.057,.899,'Verified time ratios at each elapsed budget. Lower is better.',size=11)
    fig.legend(handles=[Line2D([0],[0],color=c,lw=2,marker=m,label=t)
                        for c,t,m in zip(colors,titles,'os^D')],
               loc='upper right',bbox_to_anchor=(.985,.97),ncol=2,frameon=False)
    for b in range(3):
        for j,t in enumerate(['compact','fifo','match']):
            ax=axes[j,b]
            if j==0:ax.set_title('Block '+str(b+1),loc='left',size=11,weight='bold')
            if b==0:ax.set_ylabel(['Compaction','Queue · log scale','Proof time (s)'][j],weight='bold',size=11)
            if j!=2:
                ax.axhline(1,color='#687a88',ls='--',lw=1)
                for idx,a in enumerate('ABCD'):
                    v={r['point']:r['median'] for r in rows if r['id']==str(b+1)+a+t and r['gate']=='V'}
                    ys=[float(v[str(i)] or 'nan') for i in STEPS]
                    ax.plot(STEPS,ys,marker='os^D'[idx],color=colors[idx],ms=5,lw=1.8)
                ax.set_xticks(STEPS)
                if j==1:queue_scale(ax)
                else:ax.set_ylim(.4,1.55)
            else:
                for idx,a in enumerate('IS'):
                    points=[float(r['charge']) for r in matched if r['id']==str(b+1)+a+t]
                    ax.plot(range(1,7),points,color=['#334655','#b24661'][idx],
                            marker='o^'[idx],label=['Individual proof','Shared proof'][idx],ms=5,lw=1.8)
                ax.set_ylim(0,65)
                ax.set_xticks(range(1,7))
                if b==0:ax.legend(frameon=False,loc='upper left',fontsize=9)
            ax.tick_params(length=0,labelsize=9,pad=5)
            ax.spines[:].set_visible(False)
            ax.grid(axis='y',color='#dce3e8',lw=.7)
            ax.set_axisbelow(True)
    fig.text(.08,.034,'Top rows show elapsed seconds since reveal. Bottom row shows cumulative time to prove each of six fixed functions in separate sessions.',size=10)
    p=ROOT/'individual.svg'
    fig.savefig(p,metadata={'Date':None})
    p.write_text(''.join(l.rstrip()+'\n' for l in p.read_text().splitlines()))
    if len(sys.argv)>1:fig.savefig(str(sys.argv[1])+'.png',dpi=90)


if __name__=='__main__':draw()
