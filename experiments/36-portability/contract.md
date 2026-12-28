# Principal contract · exact unsigned sums

Little-endian Linux, 8-byte words and pointers, SysV AMD64 and AAPCS64. Each input descriptor is a pointer to limbs, logical length and allocated capacity (u64). Read exactly within logical ranges, including noncanonical high zeros. The public client sums 0..4096 descriptors. The public binary addition has the same semantics for two descriptors. Return u64 canonical length (0 for zero), or the following errors in priority order.

1. UINT64_MAX for count over 4096, destination capacity over 4097, any length greater than capacity, or input capacity over 4096.
2. UINT64_MAX−1 if the caller-provided scratch count is below 4097 or above 8194 words.
3. UINT64_MAX−2 if the final natural sum needs more words than the destination capacity.

Validate count and output capacity before reading descriptors. Check all lengths before accessing limb data. Metadata and scratch errors store nothing. After validation the first 4097 words of scratch may be modified, even on overflow. A successful call writes only the live low prefix of the output. No error permits any store to the output. Preserve all other memory outside private stack. Nonnegative operands and 4096 < 2^64 imply 4097 words suffice throughout. The oracle evaluates with unbounded integers.

Assume valid aligned, nonwrapping, accessible regions and valid descriptor array for in-range count, readable logical inputs on valid metadata, writable output of declared valid size, and readable/writable scratch at valid count. Empty regions may have null pointers. Code, descriptors, data, output, scratch and private frames disjoint except read-only sharing of input data, and binary addition allows output exactly at operand zero with adequate backing allocation and no overlap with the other input. No partial overlap, races or aliasing references that preclude the stated accesses. Stack <= 4 KiB per worker, no heap. Start with disjoint sequence output. All admissible requests must terminate.

## Shared worker boundary

The low-level leaf takes (d, a, b, n, m), all pointers or u64. Input a has n words, b has m, 0 <= m <= n <= 4096 for the pilot. Write n low words of the exact sum into d, return the final carry 0 or 1. No other writes. Empty means zero carry. d is disjoint from both or exactly a. Read inputs before overlapping writes. The general client may use the same operation with n up to 4097. The addition and accumulator adapters sort by length or zero-extend, use scratch and validate before committing. The worker itself has no capacity or error checks. A worker proof leaves these caller obligations separate.
