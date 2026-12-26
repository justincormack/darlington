"""Display all six sequences and all four registered checkpoints."""
from study import D,records,jobs
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
mpl.rcParams.update({'svg.hashsalt':'exp30','svg.fonttype':'none',
    'font.size':10,'axes.spines.top':False,'axes.spines.right':False,
    'axes.spines.left':False,'axes.edgecolor':'#ccdae2','text.color':'#172838',
    'xtick.color':'#425365','ytick.color':'#425365'})
def draw():
    scores=records(D/'scores.csv')
    fig,axes=plt.subplots(2,3,figsize=(12,6),sharex=True,sharey='row')
    fig.subplots_adjust(top=.81,bottom=.15,wspace=.12,hspace=.25,left=.11,right=.96)
    colors=['#126c86','#ac4724']
    for col in range(3):
        axes[0,col].set_title('Pair '+str(col+1),fontsize=12,fontweight='bold',pad=10)
        for row,key in enumerate(['primary','unseen']):
            ax=axes[row,col]
            ax.set_yticks(list(range(8)) if row==0 else [0,5,10,15,20,25,27])
            ax.set_ylim((-.5,7.5) if row==0 else (-1,28.5))
            ax.tick_params(length=0,pad=5)
            ax.grid(axis='y',color='#e4ebf0')
            if col==0:
                ax.set_ylabel(['Representatives   /  7','All held out   /  27'][row],labelpad=10)
            for i,r in enumerate('TD'):
                rows=[q for q in scores if q['mode']=='blind' and q['job'][:2]==r+str(col+1)]
                assert len(rows)==4
                x=[float(q['cumulative'])/60 for q in rows]
                y=[int(q[key]) for q in rows]
                ax.plot(x,y,marker=['o','D'][i],markersize=[8,5][i],lw=1.8,
                        color=colors[i],mfc=['white',colors[i]][i],mew=1.6)
                for t,v,q in zip(x,y,rows):
                    if q['escapes']:
                        ax.plot(t,v,'x',color='black',markersize=11,mew=1.7)
    fig.legend(handles=[Line2D([0],[0],color=colors[i],marker=['o','D'][i],
                mfc=['white',colors[i]][i],label=r) for i,r in enumerate(['Instruction templates','Data flow'])],
                ncols=2,loc='upper center',frameon=False,bbox_to_anchor=(.53,.98))
    fig.supxlabel('Cumulative minutes including review  ·  four deliveries per author  ·  no hints',fontsize=11,y=.035)
    f=D.parent/'coverage.svg'
    fig.savefig(f,metadata={'Date':None})
    f.write_text(''.join(line.rstrip()+'\n' for line in f.read_text().splitlines()))
    return fig

if __name__=='__main__':draw()
