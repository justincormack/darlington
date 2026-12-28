"""Absolute paired results per class. Run after score.py on a scored directory."""
from pathlib import Path
from statistics import median as med
import sys,csv
from collections import defaultdict

folder=Path(sys.argv[1])
def outrow(w,*items):
    w.writerow([round(x,5) if isinstance(x,float) else x for x in items])

def val(row,key):
    return int(row[key])

def observations(path):
    series=defaultdict(list)
    for row in csv.DictReader(path.open()):
        key=row['class'],row['rep'],row['arm']
        series[key].append(row)
    for (c,rep,arm),rows in series.items():
        if int(rep)<0: continue
        marks={r['phase']:r for r in rows}
        last=marks['done']
        delta=lambda k,to,fr: (val(marks[to],k)-val(marks[fr],k))/1e6
        result={'cpu_ms':val(last,'cpu')/1e6,'wall_ms':val(last,'wall')/1e6,
                'ops_per_s':val(last,'ops')*1e9/val(last,'wall'),
                'caller_cpu_ms':delta('cpu','foreground','open'),
                'caller_wall_ms':delta('wall','foreground','open'),
                'close_wall_ms':delta('wall','closed','foreground'),
                'reopen_wall_ms':delta('wall','reopened','closed'),
                'final_close_wall_ms':delta('wall','done','reopened'),
                'peak_kib':val(last,'peak'),'retained_kib':val(marks['foreground'],'rss'),
                'file_bytes':val(last,'size'),'growth_bytes':val(last,'size')-val(marks['start'],'size'),
                'written':val(last,'writes'),'read':val(last,'reads'),
                'logical':val(last,'bytes'),
                'amplification':val(last,'writes')/val(last,'bytes') if val(last,'bytes') else 0,
                'idle_cpu_ms':0,'idle_writes':0}
        for previous,current in zip(rows,rows[1:]):
            if current['phase']=='idle':
                result['idle_cpu_ms']+=(val(current,'cpu')-val(previous,'cpu'))/1e6
                result['idle_writes']+=val(current,'writes')-val(previous,'writes')
        yield c,arm,rep,result

with (folder/'lifecycle.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    first=True
    for path in sorted(folder.glob('*_*.csv')):
        ident,history=path.stem.split('_')
        stats=defaultdict(list)
        for c,a,r,res in observations(path):
            if first:
                outrow(w,'id','history','class','arm',*res)
                first=False
            stats[c,a].append(list(res.values()))
        for (c,a),rows in sorted(stats.items()):
            assert len(rows)==7
            outrow(w,ident,history,c,a,*map(med,zip(*rows)))
