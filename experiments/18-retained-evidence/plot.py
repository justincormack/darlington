"""Both repetitions are shown separately. Keep the interventions and controls visible."""
from score import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter,FixedLocator,NullFormatter

matplotlib.rcParams.update({'svg.hashsalt':'evidence18','svg.fonttype':'none',
    'text.color':'#173448','font.size':10,'axes.labelcolor':'#173448',
    'xtick.color':'#34566b','ytick.color':'#34566b','axes.spines.top':False,
    'axes.spines.left':False,'axes.spines.right':False,'axes.edgecolor':'#bfd2dc'})

def plot():
    with (D/'attempts.csv').open() as f:rows=list(csv.DictReader(f))
    fig,axes=plt.subplots(4,3,figsize=(11.8,8),sharex='col')
    fig.subplots_adjust(left=.232,right=.965,top=.798,bottom=.155,wspace=.2,hspace=.32)
    fig.text(.04,.94,'What did fresh maintainers deliver?',weight='bold',size=19)
    fig.text(.042,.892,'Each pair shows two independent sessions. Lower is better within a task and column.',size=11)
    for j,title in enumerate(['Time to final file (s)','Output tokens','Runtime / control']):
        axes[0,j].set_title(title,loc='left',size=11,weight='bold',pad=12)
    labels=[('sparse','Sparse','First visits'),('correction','Corrections','Snapshot'),
            ('unique','Distinct','Direct'),('dense','Dense','Snapshot')]
    for i,(t,name,control) in enumerate(labels):
        y=axes[i,0].get_position().y0+.064
        fig.text(.042,y+.01,name,size=12,weight='bold')
        fig.text(.042,y-.017,control+' control',size=9,color='#43667b')
        for j,ax in enumerate(axes[i]):
            ax.set_ylim(3.5,-.5)
            ax.set_yticks(range(4),list('ABCD') if j==0 else ['']*4)
            ax.tick_params(axis='y',length=0,pad=8)
            ax.set_axisbelow(True)
            ax.grid(axis='x',color='#dee6ed')
            if j==2:
                ax.set_xscale('log',base=2)
                ax.axvline(1,ls='--',lw=1.1,color='#65738b')
            for g,group in enumerate('ABCD'):
                block=[r for r in rows if r['task']==t and r['group']==group]
                assert len(block)==2
                for r in block:
                    if r['accepted']!='1' or not r['output']:continue
                    v=[float(r['file_s']),int(r['output']),math.sqrt(float(r['ratio0'])*float(r['ratio1']))][j]
                    rep=int(r['rep'])-1
                    ax.scatter(v,g-.115+.23*rep,s=37,c=['#00685e','#b04b15'][rep],
                               marker=['o','^'][rep],zorder=4,edgecolors='white',linewidths=.5)
    for j in range(2):axes[3,j].set_xlim(left=0)
    ax=axes[3,2]
    ax.xaxis.set_major_locator(FixedLocator([2.**n for n in range(-6,6)]))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x,i: f'{x:g}×' if x>=1 else '1/'+str(round(1/x))))
    ax.xaxis.set_minor_formatter(NullFormatter())
    fig.text(.04,.07,'A   Source and tests       B   + reference       C   + properties and proofs       D   + history and performance evidence')
    fig.text(.04,.03,'Runtime combines the two paired median ratios by geometric mean. The dashed line marks parity with the task control.',size=9)
    fig.text(.79,.94,'●  First',color='#00685e')
    fig.text(.87,.94,'▲  Second',color='#b04b15')
    path=E/'evidence.svg'
    fig.savefig(path,metadata={'Date':None})
    path.write_text('\n'.join(line.rstrip() for line in path.read_text().splitlines())+'\n')
    plt.close(fig)
if __name__=='__main__':plot()
