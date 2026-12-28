# Rust baseline

Let B = 2^64. Each C-layout V has two u64 words at offsets 0 and 8.
The conversion to u128 gives lo + B hi exactly. Splitting reverses
it by truncation and a logical shift. Every bit pattern is valid.

- vlen returns 2 for nonzero hi, otherwise 1 for nonzero lo and 0 for zero.
- vcmp compares unsigned values. Below returns 0. The remaining cases
  return 1 plus the greater-than bit, in the range 1 through 2.
- vadd and vsub wrap modulo B², propagating low carry or borrow into hi.
  vmul wraps in the same ring. Its full low-word product contributes
  both words. Each cross product contributes its low word to hi, and
  the high-high term vanishes since it contains B².
- poly forms t = a x + b and then t x + c using those same wrapping
  operations inline. Reducing at each step preserves congruence modulo
  B², so the result represents a x² + b x + c even when t overflows.
  Both words are always defined for the adapter's length and prefix checks.

The C caller must supply an 8-byte aligned, non-null pointer to one
contiguous initialized region, readable and immutable throughout the call.
It spans 16 bytes for vlen, 64 for poly and 32 otherwise, separate from
code and stack. Shared aliases are fine. Fixed indexes stay in bounds.
The optimized object reads only those input words, returns through RAX
(and RDX for hi), and uses no private stack, stores, SIMD, loops or calls.

One implementation and one successful optimized compile with rustc 1.99.1.
Inspected objdump and linked a temporary shared object with GCC 14.2.
One Python ctypes run checked all six symbols against integer arithmetic
on all 1,296 quadruples over {0, 1, B−1, B, 2^127, B²−1} plus 10,000
random full-width quadruples (seed 35). All passed. Elapsed effort in
seconds is base.time minus base.start.
