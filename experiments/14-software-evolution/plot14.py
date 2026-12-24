"""Draw cumulative benefit and costs from the published tables."""
from ledger import *
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
import numpy as np
matplotlib.rcParams.update({'svg.hashsalt':'ripgrep-14','svg.fonttype':'none','font.family':'DejaVu Sans',
    'font.size':10,'text.color':'#153243','axes.labelcolor':'#153243','xtick.color':'#445a66',
    'ytick.color':'#445a66','axes.spines.top':False,'axes.spines.right':False,
    'axes.spines.left':False,'axes.edgecolor':'#c1cdd2'})
def render(folder):
    base=[x for x in csv.DictReader((D/'progress.csv').open()) if x['mix']=='primary' and x['every']=='1']
    fig,axs=plt.subplots(2,1,figsize=(10,7.5),sharex=True)
    fig.subplots_adjust(top=.815,left=.115,bottom=.17,right=.945,hspace=.49)
    fig.text(.048,.945,'What survives 50 upstream changes?',size=19,weight='bold')
    fig.text(.05,.9,'Cumulative seconds   /   1,000 bundles per revision   /   Deployment at every step',size=11)
    colors=['#00746b','#b34813','#5c51a4']
    for i,(ax,title) in enumerate(zip(axs,['Running the same searches','After builds, checks and elapsed effort'])):
        ax.grid(axis='y',color='#e1e8ea',lw=.8)
        ax.axhline(0,color='#80939f',lw=.85)
        ax.set_xticks(range(0,51,5))
        ax.set_xlim(0,50)
        ax.set_title(title,loc='left',fontsize=12,weight='bold',pad=10)
        ax.set_ylabel('Seconds saved')
        for p,l,c,style in zip(['AB','AC','BC'],['B over upstream','C over upstream','C over B'],colors,['-','--',':']):
            data=[x for x in base if x['pair']==p]
            # B and C ship identical executables. Show observed contrasts in the
            # upper panel, assign no runtime advantage between them below.
            values=np.array([1000*float(x['saving_s']) for x in data])
            if i:
                if p=='BC':values[:]=0
                values-=np.array([sum(float(x[k]) for k in ['build_extra','policy_extra','elapsed_extra']) for x in data])
            ax.plot(range(51),values,label=l,color=c,ls=style,lw=2.4)
    axs[-1].set_xlabel('Upstream transition')
    axs[0].legend(loc='upper left',frameon=False,ncol=3,fontsize=9)
    fig.text(.05,.072,'B integrates edits directly. C retains executable alternatives. The upper panel includes timing noise.',size=9)
    fig.text(.05,.043,'Below, identical B and C binaries earn no speed credit over each other. One elapsed second costs one machine second.',size=9)
    fig.savefig(folder/'cumulative.svg',metadata={'Date':None})
    svg=folder/'cumulative.svg'
    svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
    plt.close(fig)
if __name__=='__main__':render(E)
