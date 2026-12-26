"""Summarise repeated loop bodies for splitting before construction."""
from pathlib import Path
import re, subprocess, hashlib
L = Path(__file__).resolve().parents[2]/'.lake/e30/links'

def loops(f):
    dis=subprocess.check_output(['objdump','-d','-Mintel','--no-show-raw-insn','--disassemble=work',f],text=True)
    code={int(a,16):b.strip() for a,b in re.findall(r'^\s+([0-9a-f]+):\s+([^\n]+)',dis,re.M)}
    for p,s in code.items():
        m=re.match(r'j\w+\s+([0-9a-f]+)',s)
        if m and (t:=int(m[1],16))<p:
            sub=[b for a,b in code.items() if t<=a<=p]
            if any('vperm' in x for x in sub): yield sub

if __name__=='__main__':
    for f in sorted(L.glob('*.0')):
        print(f.stem,end=' ')
        for sub in loops(f):
            key=' '.join(s.split()[0] for s in sub)
            print(hashlib.sha256(key.encode()).hexdigest()[:6],len(sub),key.count('vperm'),sub[0],*sub[-3:],end='; ')
        print()
