# Normalisation submission

The four suffix ORs contribute one each when nonzero. The first comparison gives a borrow on zero. Subtracting EAX from itself with that borrow produces either 0 or 0xffffffff. Adding two minus the next borrow modulo 2^32 restores the missing count and adds the second one. The remaining two counts fit without wrap, and each EAX write clears the high half of RAX.

This removes one instruction and shortens the accumulator encodings. I kept the helper branchless given the mixed lengths. Caller throughput could still be dominated by copying, branch prediction and the carry chain. Processor handling of self-subtraction with borrow may also affect speed. No timing claim is made before the common measurements.

One Lean check passed in 37.503 seconds elapsed from open.start, including design and proof. The local Boolean identity covers the modular adjustment, allowing the unchanged ok2 proof to apply. As before the model describes nonzero suffixes by Boolean OR. Assembly equivalence and ABI checks are left to the common service.
