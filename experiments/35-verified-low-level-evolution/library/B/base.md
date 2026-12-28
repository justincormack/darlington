# Library B

Let B = 2^64. Every pair represents lo + B·hi, with both limbs in [0,B).
The accumulator keeps lo in RAX and hi in RDX. All pairs are valid, including
those with zero high limbs. A zero high limb gives length 0 or 1 according to
whether lo is zero. Any other high limb gives length 2. Unsigned comparison
uses the high limbs if they differ and otherwise the low limbs. SETA preserves
carry, so the following SBB computes [greater] + 1 − [less].

ADD/ADC and SUB/SBB propagate the low carry or borrow once and discard any
overflow from the high limb, giving reduction modulo B². For (l + B·h) times
(u + B·v), MUL computes the full unsigned l·u. The high limb additionally
receives h·u + l·v modulo B. Signed IMUL has the same low bits as unsigned
multiplication since changing a factor by B leaves its residue unchanged.
The term B²·h·v vanishes. The macro preserves x in R8 and R9 throughout
poly. Starting from a, each multiplication and paired addition restores the
accumulator invariant, first for a·x + b, then for (a·x + b)·x + c. Reduction
after each step preserves the final residue and leaves the exact pair for
the supplied length and capacity adapter.

The input must be aligned, readable and separate from code and stack.
Each routine reads successive eight-byte words at offsets 0 through 8 for
vlen, 0 through 24 for binary operations, or 0 through 56 for poly. Inputs
may share storage with other readers. No data writes, calls or private stack
space are needed. Only caller-saved registers change, and RET takes the
return address from the stack.

GCC 14.2 assembled the candidate on the first attempt, 34.14 seconds after
base.start. One local C test run using unsigned __int128 passed all six
routines for all 65,536 combinations of 0, 1, 2^63 and 2^64−1 across the
eight input words, plus 1,000,000 pseudorandom tuples.
