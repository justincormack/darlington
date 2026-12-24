"""Check final executables before freezing each independent reserve."""
from app_measure import *
from edge12 import verify

SETS={
 'integration':('ABHICD',FACTOR+['CH','CI']),
 'first':(list('ABCDHI')+['Ar','Ab','Dr','Db'],FACTOR+['HA','IA','CH','CI',
    ('Ar','A'),('Ab','Ar'),('Dr','D'),('Db','Dr')]),
 'shift':(list('ABCDYZ')+['Ar','Ab','Dr','Db','Zr','Zb','Ab2'],
          FACTOR+['YB','ZD','YA','ZC','ZY','ZA',('Ab','Ar'),('Ab2','Ar'),('Ab2','Ab'),
                  ('Db','Dr'),('Zb','Zr'),('Zb','Db')]),
 'revision':('ABCDRSTU',FACTOR+['RA','SB','TC','UD','SR','TR','US','UT','UR'])
}


if __name__=='__main__':
    group=sys.argv[1]
    arms,pairs=SETS[group]
    if '--freeze' in sys.argv:
        verify(group,arms)
        freeze(group,arms)
    else:
        stage('rg-'+group,'dev' if group=='integration' else group,arms,pairs)
