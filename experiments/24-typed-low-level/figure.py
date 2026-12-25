"""Primary search scores and the unscored repeat in the same process."""
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from tasks24 import *

mpl.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'24-resources','font.family':'DejaVu Sans',
                     'text.color':'#182f44','xtick.color':'#374b5f','ytick.color':'#374b5f'})
fig,axes=plt.subplots(1,2,figsize=(12,5.9))
fig.subplots_adjust(top=.73,bottom=.20,left=.16,right=.96,wspace=.22)
fig.text(.042,.91,'How did the results change on repeated calls?',fontsize=18,weight='bold')
fig.text(.042,.84,'Verified finalist time relative to a compliant control. Lower is faster. Each row shows one session.',fontsize=11)
primary=records(DATA/'sessions.csv')
warm=records(DATA/'warm.csv')
colors=['#225681','#c4511c']
for ix,(ax,t,name,bounds) in enumerate(zip(axes,TASKS,['Capped run encoding','Audited compaction'],[(.62,.91),(.33,.53)])):
    ax.spines[:].set_visible(False)
    ax.set_title(name,loc='left',fontsize=12,pad=12,weight='bold')
    ax.set_xlim(*bounds)
    ax.set_ylim(8.65,-.65)
    ax.grid(axis='x',color='#e2e9ef')
    ax.set_yticks(range(9),['Block '+str(1+i%3) for i in range(9)] if not ix else ['']*9)
    ax.tick_params(length=0,pad=5,labelsize=9)
    for i,arm in enumerate('ABC'):
        if not ix:ax.text(-.235,3*i+1,['Advice','Feedback','Enforced'][i],va='center',ha='right',transform=ax.get_yaxis_transform(),size=10,weight='bold')
        if i>0:ax.axhline(3*i-.5,color='#bdcdd8',lw=.8)
        for block in range(1,4):
            row=next(x for x in primary if x['arm']==arm and x['block']==str(block) and x['task']==t)
            a=[float(row[x]) for x in ['lo','ratio','hi']]
            xs=[float(x['ratio']) for x in warm if x['name']==row['nominee'] and x['iteration']=='3']
            for j,(lo,mid,hi) in enumerate([a,(min(xs),st.median(xs),max(xs))]):
                y=3*i+block-1+(j-.5)*.32
                ax.hlines(y,lo,hi,color=colors[j],lw=1.5)
                ax.plot(mid,y,marker=['o','D'][j],ms=5,color=colors[j])
fig.legend(handles=[Line2D([0],[0],color=c,marker=m,label=l) for c,m,l in zip(colors,'oD',['Fresh process','Third pass'])],
           frameon=False,loc='lower left',bbox_to_anchor=(.035,.06),ncol=2)
fig.text(.043,.035,'Bars span four placements. Markers show medians. Each task has its own reference and horizontal scale.',size=10)
f=ROOT/'timing.svg'
fig.savefig(f,metadata={'Date':None})
f.write_text(''.join(line.rstrip()+'\n' for line in f.read_text().splitlines()))
if '--preview' in sys.argv:fig.savefig(WORK/'timing.png',dpi=90)
