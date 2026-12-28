"""Strip withheld layers before giving each worker its isolated proof input."""
from pathlib import Path
m=Path('../pilot/Model.lean').read_text().split('#print axioms')[0]
# Give everyone identical executable definitions as the statement of the task.
# Withhold proofs, including antecedents via imports.
def keep(text, names):
    import re
    return re.sub(r'(?ms)^theorem (\w+).*?(?=^theorem |^def |^/-- |\Z)',
                  lambda a:a[0] if a[1] in names else '',text)
for arm,names in [('B1',['adc_exact']),('B2',['adc_exact','input_padded','add_exact','normalize_exact','copy_exact']),('B3',['adc_exact','input_padded','add_exact','normalize_exact','copy_exact','run_correct'])]:
    root=Path(arm)
    supplied=keep(m,names)
    if arm=='B1':
        supplied=supplied[:supplied.index('def add (')]
    if arm=='B2':
        supplied=supplied[:supplied.index('def run (')]+supplied[supplied.index('theorem copy_exact'):]
    (root/'Given.lean').write_text(supplied+'\nend Pilot\n')
def op(name,end):
    return m[m.index('def '+name+' ('):m.index(end,m.index('def '+name+' ('))]
raw=op('add','def value3')+op('normalize','theorem normalize_exact')+op('copyPrefix','theorem copy_exact')
raw=raw.replace('def add ','def rawAdd ').replace('def normalize ','def rawNorm ').replace('def copyPrefix ','def rawCopy ').replace('def run ','def rawRun ').replace(':= add f.',':= rawAdd f.').replace(':= normalize t',':= rawNorm t').replace(':= copyPrefix ',':= rawCopy ')
Path('Base.lean').write_text('import Given\nnamespace Pilot\n'+raw+'\nend Pilot\n')
