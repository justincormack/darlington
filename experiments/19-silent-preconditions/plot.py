"""Show the individual sessions. No population estimates from two repetitions."""
from score import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
matplotlib.rcParams.update({'svg.hashsalt':'directory19','svg.fonttype':'none',
    'font.size':10,'text.color':'#193b4a','axes.labelcolor':'#193b4a',
    'xtick.color':'#34566b','ytick.color':'#34566b','axes.spines.top':False,
    'axes.spines.left':False,'axes.spines.right':False,'axes.edgecolor':'#bfd2dc'})

def plot():
    with (D/'attempts.csv').open() as f:rows=list(csv.DictReader(f))
    fig,axes=plt.subplots(1,3,figsize=(11.8,5))
    fig.subplots_adjust(left=.202,right=.966,top=.7,bottom=.21,wspace=.20)
    fig.text(.038,.9,'Maintaining the directory matcher',size=19,weight='bold')
    fig.text(.04,.827,'Each mark represents a fresh session. All groups had the same reference implementation.',size=11)
    labels=['B    Reference','S    + summary','P    + proof','SP    + both','R    On request']
    colors=['#00786c','#b94d15']
    for j,(key,title) in enumerate([('charged_s','Time to final patch (s)'),('elapsed_s','Full session (s)'),('uncached','Uncached input (thousands)')]):
        ax=axes[j]
        ax.set_ylim(4.55,-.55)
        ax.set_yticks(range(5),labels if j==0 else ['']*5)
        ax.tick_params(axis='y',length=0,pad=10)
        ax.set_title(title,loc='left',pad=12,weight='bold',size=11)
        ax.set_axisbelow(True)
        ax.grid(axis='x',color='#e2ebef')
        for y in range(0,5,2):ax.axhspan(y-.48,y+.48,color='#f4f7f8',zorder=-2)
        for r in rows:
            if not r[key]:continue
            x=float(r[key])/(1000 if j==2 else 1)
            i=tasks.index(r['task'])
            y=arms.index(r['group'])+(.16 if i else -.16)
            c=colors[i]
            ax.scatter(x,y,marker=['o','^'][i],facecolors=c if r['rep']=='1' else 'white',edgecolors=c,s=43,linewidths=1.5,zorder=3)
        ax.margins(x=.14)
        ax.set_xlim(left=0)
    entries=[Line2D([0],[0],color=c,marker=m,ls='',label=l) for c,m,l in
        zip(colors,['o','^'],['Guarantee preserved','Guarantee broken'])]
    fig.legend(handles=entries,loc='lower left',bbox_to_anchor=(.025,.03),ncol=2,frameon=False)
    fig.text(.46,.068,'Filled marks show block one. Open marks show block two.',size=10)
    path=E/'sessions.svg'
    fig.savefig(path,metadata={'Date':None})
    path.write_text('\n'.join(line.rstrip() for line in path.read_text().splitlines())+'\n')
    plt.close(fig)
if __name__=='__main__':plot()
