"""Show every scored session on common scales, preserving block identity."""
from score import *
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
matplotlib.rcParams.update({'svg.hashsalt':'lean20','svg.fonttype':'none',
    'text.color':'#183c4c','axes.labelcolor':'#254052','axes.edgecolor':'#c3d6df',
    'xtick.color':'#36546a','ytick.color':'#36546a','axes.spines.top':False,
    'axes.spines.left':False,'axes.spines.right':False})
def plot():
    with (D/'attempts.csv').open() as f:rows=list(csv.DictReader(f))
    fig,axes=plt.subplots(2,3,figsize=(12,6.8))
    fig.subplots_adjust(left=.178,right=.97,top=.76,bottom=.165,wspace=.105,hspace=.28)
    fig.text(.035,.922,'Verifying three fixed Lean implementations',fontsize=20,weight='bold')
    fig.text(.036,.867,'Each point is one session. Lower values indicate less time or fewer tokens. Dark bars mark group means.',fontsize=11)
    colors=['#3b609e','#bd5318','#007967','#834598']
    labels=['A   Endpoints','B   + programs','C   + statements','D   + proofs']
    for i,t in enumerate(tasks):
        for j,(key,limit) in enumerate([('charged',50),('output',2400)]):
            ax=axes[j,i]
            if not j:ax.set_title(['Compaction','Packed sets','Ring queue'][i],fontsize=13,weight='bold',pad=12)
            ax.set_yticks(range(4),labels if not i else ['']*4)
            ax.tick_params(axis='y',length=0,pad=8)
            ax.set_ylim(3.48,-.48)
            ax.set_axisbelow(True)
            ax.grid(axis='x',color='#d9e5ed')
            for y,a in enumerate('ABCD'):
                if y%2==0:ax.axhspan(y-.5,y+.5,color='#f4f8fa',zorder=-2)
                group=[r for r in rows if r['task']==t and r['arm']==a]
                vs=[float(r[key]) for r in group]
                ax.vlines(st.mean(vs),y-.34,y+.34,color='#274253',lw=2,zorder=2)
                for r,v in zip(group,vs):
                    b=int(r['block'])-1
                    ax.scatter(v,y+(b-1.5)*.148,c=colors[b],s=39,marker='os^D'[b],edgecolors='white',linewidths=.6,zorder=3)
            assert max(float(r[key]) for r in rows)<limit
            ax.set_xlim(0,limit)
            ax.set_xticks(range(0,limit+1,10 if not j else 600))
            if i==1:ax.set_xlabel('Seconds to first accepted proof' if not j else 'Output tokens for the complete turn',labelpad=4)
    fig.legend(handles=[Line2D([0],[0],color=c,marker='os^D'[i],ls='',label=f'Block {i+1}') for i,c in enumerate(colors)],
        loc='lower center',ncol=4,frameon=False,bbox_to_anchor=(.57,.015))
    p=E/'sessions.svg'
    fig.savefig(p,metadata={'Date':None})
    p.write_text('\n'.join(l.rstrip() for l in p.read_text().splitlines())+'\n')
    plt.close(fig)
if __name__=='__main__':plot()
