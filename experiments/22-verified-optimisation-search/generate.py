"""Private, unproved evaluator sweep. Each point gets a separate Lean module."""
from itertools import product
from common import baseline


def compact(store, width, reduction):
    # Read the original slot before writing. In the reuse case w <= i.
    initial = {'push': 'Array.emptyWithCapacity n', 'fresh': 'Array.replicate n 0',
               'reuse': 'xs'}[store.split('_')[0]]
    lines = ['import Spec', '', 'def target : Kernel := fun t xs => Id.run do',
             '  let n := xs.size', f'  let mut a : Words := {initial}']
    if store != 'push':
        lines.append('  let mut w := 0')
    if reduction != 'post':
        lines.append('  let mut s : UInt32 := 0')
    if reduction == 'two':
        lines.append('  let mut u : UInt32 := 0')
    lines.append(f'  for b in [0:n:{width}] do')
    for j in range(width):
        ind = '    '
        if j:
            lines.append(f'    if b + {j} < n then')
            ind += '  '
        arr = 'a' if store.startswith('reuse') else 'xs'
        lines.append(ind + f'let x := {arr}[b + {j}]!')
        always = store.endswith('_all')
        if always:
            lines.append(ind + 'a := a.setIfInBounds w x')
        lines.append(ind + 'if x < t then')
        ind += '  '
        if store == 'push':
            lines.append(ind + 'a := a.push x')
        else:
            if not always:
                lines.append(ind + 'a := a.setIfInBounds w x')
            lines.append(ind + 'w := w + 1')
        if reduction != 'post':
            acc = 'u' if reduction == 'two' and j % 2 else 's'
            lines.append(ind + f'{acc} := {acc} + x')
    if store != 'push':
        lines.append('  a := a.shrink w')
    total = {'post': 'a.foldl (· + ·) 0', 'one': 's', 'two': 's + u'}[reduction]
    lines.append(f'  return (a, {total})')
    return '\n'.join(lines) + '\n'


def fifo(storage, index, replies):
    body = ['import Spec', '']
    if storage == 'flat':
        body += ['abbrev Store := Array Nat',
                 'def empty (c : Nat) : Store := Array.replicate c 0',
                 'def rd (a : Store) (i : Nat) := a[i]!',
                 'def wr (a : Store) (i x : Nat) := a.setIfInBounds i x']
    else:
        body += ['''structure Store where
  left : Array Nat
  right : Array Nat
def empty (c : Nat) : Store :=
  let k := (c+1)/2
  ⟨Array.replicate k 0, Array.replicate (c-k) 0⟩
def rd (a : Store) (i : Nat) :=
  if i < a.left.size then a.left[i]! else a.right[i - a.left.size]!
def wr (a : Store) (i x : Nat) : Store :=
  if i < a.left.size then {a with left := a.left.setIfInBounds i x}
  else {a with right := a.right.setIfInBounds (i - a.left.size) x}''']
    wrap = 'if j < c then j else j - c'
    idx = {'mod': 'j % c', 'wrap': wrap,
           'mask': 'if m then j &&& (c - 1) else ' + wrap}[index]
    body.append(f'def idx (c j : Nat) (m : Bool) : Nat := {idx}')
    args, finish, start = {
        'reverse': (' (acc : List Reply)', 'acc.reverse', ' []'),
        'array': (' (acc : Array Reply)', 'acc.toList', ' #[]'),
        'unwind': ('', '[]', '')}[replies]

    def step(h, n, a, reply):
        call = f'loop c m {h} {n} {a}'
        if replies == 'unwind':
            return f'emit {reply} ({call} ops)'
        extra = f'(acc.push {reply})' if replies == 'array' else f'({reply} :: acc)'
        return f'{call} {extra} ops'

    reject = step('h', 'n', 'a', '(false, none)')
    enqueue = step('h', '(n+1)', '(wr a (idx c (h+n) m) x)', '(true, none)')
    dequeue = step('(idx c (h+1) m)', '(n-1)', 'a', '(true, some (rd a h))')
    guard = '(c != 0 && (c &&& (c-1)) == 0)' if index == 'mask' else 'false'
    body.append(f'''
def loop (c : Nat) (m : Bool) (h n : Nat) (a : Store){args} :
    List Request → Result
  | [] => ({finish}, (List.range n).map fun i => rd a (idx c (h+i) m))
  | some x :: ops =>
    if n < c then {enqueue}
    else {reject}
  | none :: ops =>
    if n = 0 then {reject}
    else {dequeue}

def target : QueueFn := fun c ops => loop c {guard} 0 0 (empty c){start} ops''')
    return '\n'.join(body) + '\n'


def space(task):
    yield 'baseline', baseline(task)
    if task == 'compact':
        stores = ['push', 'fresh', 'fresh_all', 'reuse', 'reuse_all']
        for s, w, r in product(stores, [1, 2, 4], ['post', 'one', 'two']):
            if w == 1 and r == 'two':
                continue
            yield f'{s}-{w}-{r}', compact(s, w, r)
    else:
        assert task == 'fifo'
        for s, i, r in product(['flat', 'blocks'], ['wrap', 'mod', 'mask'],
                               ['reverse', 'array', 'unwind']):
            yield f'{s}-{i}-{r}', fifo(s, i, r)
