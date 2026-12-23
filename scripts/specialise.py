"""Generate the two residual expressions without including the printer in timed builds."""
from build import ROOT, OUT, LEAN, timed

path = OUT/'Expression'
path.mkdir(parents=True, exist_ok=True)
ref = (ROOT/'Benchmarks/Expression/R.lean').read_text()
printer = (ROOT/'scripts/Specialise.lean').read_text()
(path/'Generate.lean').write_text(ref + '\n' + printer)
log = path/'generation.log'
log.write_text('')
print('One-time generation including Lean startup, ns wall, ns CPU, KiB',
      timed([LEAN, '--run', 'Generate.lean'], path, log))
first, second = log.read_text().split('\n', 1)[1].split('-- second expression\n')
(path/'D.lean').write_text(first)
expr = printer.split('def second : Expr :=')[1].split('def main')[0]
(path/'Expression.lean').write_text('''theorem specialised (xs : List UInt64) : D.kernel xs = R.kernel xs := by
  simp [D.kernel, R.kernel, R.eval, R.program]

open R
def second : Expr :=''' + expr + second + '''
theorem second_example (x : UInt64) : eval second x = residual x := by
  simp [second, eval, residual]

#print axioms specialised
#print axioms second_example
''')
