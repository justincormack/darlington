"""Partition by seed. Each tree has a real .git/info/exclude at its root."""
from shared import *
def make(name,seed,n):
    root=W/name
    rng=random.Random(seed)
    base=root/'src'
    (base/'.git/info').mkdir(parents=True,exist_ok=True)
    (base/'.git/info/exclude').write_text('local.txt\n')
    (base/'.ignore').write_text('omit.txt\n')
    for i in range(n):
        d=base/f'p{i%40:02}'/f'd{i:04}'
        d.mkdir(parents=True,exist_ok=True)
        token=rng.getrandbits(64)
        (d/'read.txt').write_text((f'id={token} hit {name}\n'*8)+('rare\n' if i%67==0 else ''))
        if i%9==0:(d/'local.txt').write_text(f'hit private {token}\n')
        if i%7==0:(d/'omit.txt').write_text(f'hit filtered {token}\n')
        if i%53==0:(d/'.gitignore').write_text('tmp*\n')
    return dict(seed=seed,n=n,hash=identity(files(root)))
if __name__=='__main__':
    dump(D/'inputs.json',{name:make(name,seed,n) for name,seed,n in
                         [('dev',15001,420),('reserve',15002,680),('reserve2',15003,920)]})
