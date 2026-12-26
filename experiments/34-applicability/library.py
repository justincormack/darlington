"""Explicit theorem application. Provide the path yourself or ask local inference."""
from rules import Module

def apply(site, primitive, profile, path=None):
    module = Module(site.split('.')[0])
    proof = module.infer(site) if path is None else [primitive,profile,path]
    if not proof or proof[:2] != [primitive,profile] or not module.check(site,proof):
        return None
    return proof
