# Fixed-capacity library

Use stable exported C ABI symbols below. For the workers, no runtime allocation, external library calls, writable globals, vector instructions or feature beyond baseline x86-64. SysV. Each value V is two little-endian u64 words (lo, hi). Return V via RAX:RDX (low in RAX) using a C-compatible struct, or u64 via RAX. Function inputs named p are a single aligned pointer to a read-only array of consecutive V. All bit patterns valid. Disjoint from code, private frames and live return slots. At most 256 bytes of private stack. No variable shifts or loops in the worker. Preserve the ABI, allow named internal helper calls. Arithmetic operations are unsigned modulo 2^128 including subtraction underflow. Logical length is the minimum number of limbs, 0 for zero. No implicit preconditions on unused high words.

| Symbol | Arguments from p | Result |
|---|---|---|
| vlen | a | u64 logical length |
| vcmp | a,b | u64 0 if a<b, 1 if equal, 2 if a>b |
| vadd | a,b | V a+b |
| vsub | a,b | V a-b |
| vmul | a,b | V a*b |
| poly | x,a,b,c | V (a*x+b)*x+c |

The application is the degree-two case of Horner evaluation. The common adapter normalises the returned pair and copies exactly the live prefix if it fits caller capacity 0..2, otherwise returns 254 without writing. Capacity above 2 returns 255 without writing. The adapter is supplied and timed. Score the complete client, preserve library symbols. Document intermediates and composition. No benchmark-specific lookup tables. Scalar x or zero high limbs are frequent in development, all functions still accept full-width operands.
