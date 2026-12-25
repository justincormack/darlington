"""Plot calibration observations only."""
import csv
import sys
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt

from analyse import read
from common import ROOT, DATA


def draw():
    with (DATA/'sensitivity.csv').open() as f:
        rows = list(csv.DictReader(f))
    mem = read('capacity.json')
    keys = ['gather-full','gather-half','fused-full']
    labels = ['Separate sum, full','Separate sum, half','Fused sum, full']
    colours = ['#006D66','#2254A0','#B64924']
    mpl.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'darlington22',
                         'font.family':'DejaVu Sans','text.color':'#132c3e',
                         'xtick.color':'#425769','ytick.color':'#425769'})
    fig,(l,r) = plt.subplots(1,2,figsize=(11.7,4.4),gridspec_kw={'width_ratios':[1.38,1]})
    fig.subplots_adjust(top=.71,bottom=.22,wspace=.54,left=.176,right=.955)
    fig.text(.04,.89,'Compaction pilot   /   Speed and retained storage',size=18,weight='bold')
    fig.text(.04,.807,'Full and half refer to the fraction of the input length reserved before filtering.',size=11)
    for ax in l,r:
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0,pad=6)
        ax.set_axisbelow(True)
        ax.grid(axis='x',color='#dce3e8')
    l.set_title('Time relative to filter then sum',loc='left',weight='bold',pad=11)
    l.set_xlim(.775,1.145)
    l.set_xticks([.8,.9,1,1.1],['0.8×','0.9×','1.0×','1.1×'])
    l.axvline(1,color='#50677d',ls='--',lw=1)
    l.set_yticks([2,1,0],labels)
    l.set_ylim(-.48,2.5)
    for i,k in enumerate(keys):
        values=[float(row['geomean']) for row in rows if row['name']==k]
        l.plot([min(values),max(values)],[2-i]*2,color=colours[i],lw=2)
        l.scatter(values,[2-i]*4,color=colours[i],s=54,edgecolor='white',zorder=3)
    r.set_title('Output capacity on sparse inputs',loc='left',weight='bold',pad=11)
    r.set_yticks([2,1,0],['Full','Half','Baseline'])
    r.set_xlim(0,158000)
    r.set_xticks([0,65536,131072],['0','65,536','131,072'])
    for i,k in enumerate([*keys[:2],'baseline']):
        m = mem[k][0]
        r.barh(2-i,m['slots'],height=.45,color='#cbdae5')
        r.barh(2-i,m['live'],height=.45,color='#173b55')
        r.text(m['slots']+2200,2-i,f"{m['slots']:,}",va='center',fontsize=9)
    fig.text(.04,.05,'Left   Each dot is a code placement. Lower is faster.      Right   Dark bars show the 4,138 live words across four arrays.',fontsize=10)
    p=ROOT/'pilot.svg'
    fig.savefig(p,metadata={'Date':None})
    p.write_text(''.join(l.rstrip()+'\n' for l in p.read_text().splitlines()))
    if len(sys.argv)>1:
        fig.savefig(sys.argv[1],dpi=92)


if __name__ == '__main__':
    draw()
