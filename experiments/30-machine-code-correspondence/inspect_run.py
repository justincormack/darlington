"""Print submitted source, one receipt or notes without re-running the checker."""
from evaluate import *
import argparse
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('job',choices=jobs)
    p.add_argument('stage',choices=['0','1','2','3','packed','AD1'])
    p.add_argument('--receipt',metavar='ID.PAD')
    p.add_argument('--mode',default='blind',choices=['blind','hint','short','moved','base','role'])
    p.add_argument('--notes',action='store_true')
    a=p.parse_args()
    if a.notes:
        from summarize import read_notes
        print(read_notes(a.job)[int(a.stage)]['text'])
    elif a.receipt:
        r=read(path(a.job,int(a.stage),False))[a.mode]['rows'][a.receipt]
        print(json.dumps(r,indent=2))
    else:
        print(read(archive(a.job,a.stage))['watched']['checker.py'],end='')
if __name__=='__main__':main()
