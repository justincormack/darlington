"""Confirm the relaxed reference agrees with the actual historical implementation."""
from gates import *
if __name__=='__main__':
    assert git('diff','--name-only',OLD,NEW).decode().splitlines()==[SRC+'dir.rs']
    historical=build('relaxed','historical',get('dir.rs',NEW))
    assert 'failure' not in historical
    # The two new modules are registered but unreachable from the historical file.
    historical['observations']=measure('historical')
    assert historical['observations']==load(D/'gates.json')['relaxed-ref']
    save(D/'historical.json',historical)
