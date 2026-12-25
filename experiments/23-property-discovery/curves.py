"""Plots for the three complete blocks. No interpolation over missing deliveries."""
import sys
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from records23 import *

ARMS=['A','B','C','D','E','F1','F2']
TASKS=['compact','partition','runs']
TITLES=['Changed compaction','Stable partition','Run-length encoding']
LABELS=['A   Starter','B   Winner','C   Data','D   Explanation','E   Advice','F1   Feedback','F2   Enforced']
COLORS=['#3d506b','#0a7878','#bf5b14','#5143a3','#8f4169','#1771bd','#5f7822']
mpl.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'property23','font.family':'DejaVu Sans',
                     'text.color':'#172d43','xtick.color':'#374b5f','ytick.color':'#374b5f'})

def save(fig,name):
    f=ROOT/(name+'.svg')
    fig.savefig(f,metadata={'Date':None})
    f.write_text(''.join(l.rstrip()+'\n' for l in f.read_text().splitlines()))
    if '--preview' in sys.argv:fig.savefig(WORK/(name+'.png'),dpi=95)

def clean(ax):
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0,pad=5,labelsize=9)
    ax.set_axisbelow(True)

def final(rows):
    fig,axes=plt.subplots(1,3,figsize=(13.4,5))
    fig.subplots_adjust(top=.74,bottom=.19,left=.136,right=.976,wspace=.12)
    fig.text(.044,.916,'What did each agent deliver after 135 seconds?',size=18,weight='bold')
    fig.text(.044,.846,'Verified runtime relative to the ordinary starter. Each marker is one search. Lower is better.',size=11)
    for j,t in enumerate(TASKS):
        ax=axes[j]
        clean(ax)
        ax.set_title(TITLES[j],loc='left',weight='bold',fontsize=11,pad=10)
        ax.set_yticks(range(7),LABELS if j==0 else ['']*7)
        ax.set_ylim(6.65,-.65)
        ax.grid(axis='y',lw=.65,color='#dae4ee')
        shown=[r for r in rows if r['task']==t and r['gate']=='V' and r['point']=='135' and r['arm'] in ARMS]
        for r in shown:
            i=ARMS.index(r['arm'])
            b=int(r['block'])-1
            y=i+(b-1)*.2
            if not r['ratio']:
                ax.text(.04,y,'miss',size=7)
                continue
            ax.hlines(y,float(r['lo']),float(r['hi']),color=COLORS[i],lw=1.6)
            ax.plot(float(r['ratio']),y,marker='os^'[b],mfc=COLORS[i] if r['robust']=='1' else 'white',
                    mec=COLORS[i],ms=5)
        ax.set_xlim([(.4,.85),(.56,.92),(.15,.27)][j])
    fig.legend(handles=[Line2D([0],[0],color='#31425d',marker='os^'[i],ls='none',label=f'Block {i+1}') for i in range(3)],
               loc='upper right',bbox_to_anchor=(.985,.97),frameon=False,ncol=3)
    fig.text(.044,.058,'Bars span four placements. All finalists met the 5% target at all placements and the storage limit. Axis ranges differ by task.',size=10)
    save(fig,'final')

def paths(rows):
    fig,axes=plt.subplots(3,3,figsize=(14,9))
    fig.subplots_adjust(top=.8,bottom=.10,left=.10,right=.962,hspace=.52,wspace=.28)
    fig.text(.05,.94,'Search quality and delivery coverage',size=18,weight='bold')
    fig.text(.05,.89,'Median runtime ratios for the three searches. Hollow markers indicate fewer than three deliveries.',size=11)
    fig.legend(handles=[Line2D([0],[0],color=c,lw=2,marker=m,label=l) for c,l,m in zip(COLORS,LABELS,'os^DovX')],
               loc='upper left',bbox_to_anchor=(.04,.886),ncol=7,frameon=False,fontsize=9)
    for j,t in enumerate(TASKS):
        for col,(gate,steps,head) in enumerate([('T',PLAN['steps'],'Tested by seconds'),
                                              ('V',PLAN['steps'],'Verified by seconds'),
                                              ('V',[2,5,10],'Verified by distinct workers')]):
            ax=axes[j,col]
            clean(ax)
            ax.grid(axis='y',color='#d8e2ec',lw=.7)
            ax.axhline(1,color='#69798c',lw=1,ls='--')
            ax.set_title(head,loc='left',size=11,weight='bold',pad=8)
            if col==0:ax.set_ylabel(TITLES[j],weight='bold',size=11,labelpad=7)
            ax.set_xticks(steps)
            for i,a in enumerate(ARMS):
                vs=[]
                marker='os^DovX'[i]
                for x in steps:
                    key=('n' if col==2 else '')+str(x)
                    matches=[r for r in rows if r['arm']==a and r['gate']==gate and r['task']==t and r['point']==key and r['ratio']]
                    val=st.median(float(r['ratio']) for r in matches) if matches else float('nan')
                    vs.append(val)
                    ax.plot(x,val,marker=marker,mec=COLORS[i],ms=5,zorder=3,
                            mfc='white' if len(matches)<3 else COLORS[i])
                ax.plot(steps,vs,color=COLORS[i],lw=1.5)
            ax.margins(x=.09,y=.15)
    fig.text(.05,.03,'Lower ratios are better. Gaps indicate no delivery. The dashed line marks reference time. The worker count includes blocked and speculative tests.',size=10)
    save(fig,'curves')

if __name__=='__main__':
    data=records(DATA/'points.csv')
    final(data)
    paths(data)
