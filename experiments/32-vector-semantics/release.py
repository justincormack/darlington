"""Expose only the designated primary region, retaining all secondary loops."""
from jobs import *
import csv
def release(ks):
    regions=cli.read(D/'regions.json')
    for row in csv.DictReader(open(R/'corpus/regions.csv')):
        k=row['key']
        if k in ks:
            a,b=[int(row[t],16) for t in ('header_hex','branch_hex')]
            regions[k]=[a,b,'scan' if k.startswith('Q') else 'pair']
            print(k,a,b,flush=True)
    assert all(k in regions for k in ks)
    cli.write(D/'regions.json',regions)
if __name__=='__main__':
    release(sys.argv[4:])
    launch(sys.argv[1],sys.argv[2],sys.argv[4:],int(sys.argv[3]))
