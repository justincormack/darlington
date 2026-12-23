from matrix import PROFILES, batch, sys
from signs import signals

stages={
    'edit': [('joined',PROFILES[:-1])]+[(v+'Edit',['1','3','release']) for v in
             ['base','lanes','share','split','equal','dense','joined']],
    'scan': [('dense',PROFILES),('share',PROFILES[:-1])],
    'bounds': [(v,PROFILES[:-1]) for v in ['checked','assume']],
    'equal': [('equal',PROFILES[:-1])],
    'split': [('visit',['1','3','release']),('split',PROFILES[:-1])],
    'sum': [('scalar',['1','3','novec','release']),('lanes',PROFILES)],
    'pair': [('base',['both']),('lanes',['both']),('pairs',PROFILES+['both'])],
}

if __name__=='__main__':
    stage=sys.argv[1]
    batch(stage,[(v,p) for v,profiles in stages[stage] for p in profiles])
    signals(stage)
