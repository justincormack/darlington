from run13 import *
import random

if __name__=='__main__':
    for m in ['ordinary','large']:
        save('probe-'+m,trial('M',128000,3,107,m,4))
    for seed in [201,202,203]:
        arms=list('ABNH')
        random.Random(seed).shuffle(arms)
        for a in arms:
            save(f'dev-{seed}-{a}',trial(a,128000,3,seed,'large' if seed==202 else 'ordinary',4))
