"""Approximate non-blank, non-// Rust lines outside cfg(test) modules."""
import sys, re
from pathlib import Path
for path in map(Path,sys.argv[1:]):
    impl=test=0
    for f in (path/'src').rglob('*.rs'):
        text=f.read_text()
        def count(s):
            return sum(bool(x.strip()) and not x.lstrip().startswith('//') for x in s.splitlines())
        other=re.sub(r'^#\[cfg\(test\)\]\s*mod \w+\s*\{.*?^\}', '', text, flags=re.M|re.S)
        impl+=count(other)
        test+=count(text)-count(other)
    external=sum(count(f.read_text()) for f in (path/'tests').rglob('*.rs'))
    print(path.name,impl,test,external)
