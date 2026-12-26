import re,sys
from pathlib import Path
import lab

def variants(src):
    seen={src}
    for k in [1,2,4,8]:
        for b in ['false','true']:
            alt=re.sub(r'(const\s+K\s*:\s*usize\s*=\s*)\d+;',rf'\g<1>{k};',src)
            alt=re.sub(r'(const\s+ALT\s*:\s*bool\s*=\s*)\w+;',rf'\g<1>{b};',alt)
            if alt not in seen:
                yield f'{k}-{b}',alt
                seen.add(alt)
    for attr in ['never','always']:
        alt=re.sub(r'(?m)^pub fn (query|build|aggregate)\b',rf'#[inline({attr})]\npub fn \1',src)
        if alt not in seen and '#[inline' not in src: yield attr,alt
if __name__=='__main__':
    source=Path(sys.argv[1]).read_text()
    for n,v in variants(source):lab.submit(v,3,sys.argv[1]+':'+n)
