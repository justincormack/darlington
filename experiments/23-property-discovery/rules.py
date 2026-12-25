"""Frozen diagnostic limits on events emitted in the Solution translation unit."""
def violations(count,n,required_pairs):
    flags=[]
    if count['copied']>n:flags.append('shared indexed update volume')
    if count['ctors']>required_pairs+8:flags.append('constructor traffic')
    return flags
