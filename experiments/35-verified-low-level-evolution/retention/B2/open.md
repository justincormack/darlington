## Forecast

Keep the branchless suffix tests for unpredictable lengths. Fold the initial zeroing into the first tally via sbb %eax,%eax, giving -1 or 0 modulo 2^32. Use sbb $-2,%eax next, restoring the nonnegative count of the top two suffixes, then count the remaining suffixes as before. Expect a small or undetectable complete caller speedup because this removes one instruction but leaves the suffix dependence and caller branches intact. Reuse width_eq or ok2 by proving equality of the first two tallies.

## Submission

Used the forecast approach. RCX accumulates full 64-bit suffix ORs. CMP against 1 sets carry exactly for zero. The first self-subtract discards the incoming value of EAX. The next subtract adds two less the second carry modulo 2^32. This gives a count in 0..2, so neither of the final two increments can wrap. Writing EAX zero-extends to RAX. No scratch writes or additional branches are introduced.

Open.lean models suffix nonzero tests as in width and the wrapped first pair explicitly. The four Boolean cases suffice for tally_eq, after which ok2 applies. Lean passed on the first check, 30.348 seconds from open.start. I have not linked, symbolically checked or timed the assembly. Any speedup depends on how the processor handles self-subtraction and on how much of caller latency comes from this helper.
