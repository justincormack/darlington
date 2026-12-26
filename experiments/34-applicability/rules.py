"""Specialise calls in the closed Experiment 34 language."""
import json
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MAIN = ['east', 'north', 'south', 'west']
OPS = ('pack', 'update')

def load(name):
    return json.loads((ROOT / name).read_text())

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()

def links():
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for d in ('compact', 'sparse') for p in (ROOT / d).glob('lib[ab]*.so')}

class Module:
    """Input is well-formed acyclic SSA. Cache the symbol table."""
    def __init__(self, name, code=None):
        self.name = name
        self.code = load('corpus/' + name + '.json') if code is None else code
        self.env = {f+'.'+n: expr for f, body in self.code.items()
                    for n, *expr in body}
        if len(self.env) != sum(map(len, self.code.values())):
            raise ValueError('duplicate binding')

    def discover(self):
        for f, body in self.code.items():
            for n, op, *args in body:
                if op in OPS or (op == 'call' and self.env[f+'.'+args[0]][0] == 'kernel'):
                    yield self.name+'.'+f+'.'+n

    def infer(self, site):
        # Ordinary constant propagation stops at sealed interfaces.
        _, f, n = site.split('.')
        path = []
        def value(f, x, trace=False):
            key = f+'.'+x
            if trace:
                path.append(key)
            op, *a = self.env[key]
            if op == 'id':
                return value(f, a[0], trace)
            if op == 'get':
                g = a[0]
                return value(g, self.code[g][-1][0], trace)
            if op == 'cut':
                base = value(f, a[0], trace)
                return base - a[1] if type(base) == int else None
            if op == 'arena' and a[1]:
                return a[0]
            if op in ('stride','span'):
                return ('schedule', a[0] if a else 1)
            if op in ('kernel','data'):
                return a[0]
        op, *args = self.env[f+'.'+n]
        if op == 'call':
            op = value(f, args.pop(0))
        if op not in OPS:
            return
        p = value(f, args[0])
        arg = value(f, args[1], True)
        if p not in (0,1,2):
            return
        if op == 'pack':
            if type(arg) != int or arg < (12 if p == 1 else 32799):
                return
        elif arg != ('schedule', 1 if p == 2 else 16):
            return
        return [op, p, path]

    def check(self, site, proof):
        # Validate every edge of a supplied producer path independently of inference.
        mod, f, n = site.split('.')
        prim, p, path = proof
        if mod != self.name or prim not in OPS or type(p) != int or p not in range(3):
            return False
        op, *args = self.env[f+'.'+n]
        if op == 'call':
            k = f+'.'+args.pop(0)
            while self.env[k][0] == 'id':
                k = f+'.'+self.env[k][1]
            if self.env[k] != ['kernel',prim]:
                return False
        elif op != prim:
            return False
        x, y = args
        if self.env[f+'.'+x] != ['data',p]:
            return False
        expected, off = f+'.'+y, 0
        for j, key in enumerate(path):
            if key != expected:
                return False
            fn = key.split('.')[0]
            tag, *a = self.env[key]
            if tag == 'get':
                expected = a[0]+'.'+self.code[a[0]][-1][0]
            elif tag in ('id','seal','cut'):
                if tag == 'cut':
                    if prim != 'pack' or a[1] < 0:
                        return False
                    off += a[1]
                expected = fn+'.'+a[0]
            elif j+1 != len(path):
                return False
            elif prim == 'pack':
                return tag == 'arena' and a[1] == 1 and a[0] >= off + [32799,12,32799][p]
            else:
                return [tag,*a] in ([['span'],['stride',1]] if p == 2 else [['stride',16]])
        return False

    def generate(self, site, proof, builds):
        if not self.check(site, proof):
            raise ValueError(site)
        op, p, _ = proof
        worker = 'runA' if op == 'pack' else 'runB'
        args = [worker, 1, p]
        return [site, args, digest([site, self.code, proof, args, builds, 'rule34.1'])]
