# Frozen pilot contract · SysV x86-64, no host callbacks

Entry `sum35` takes one naturally aligned exclusive pointer in RDI to a 13-word frame of u64. Return a u64 in RAX. Word indices follow.

| Word | On entry |
|---|---|
| 0,1,2 | lengths a and b (0..3), output capacity (0..4) |
| 3..5 | x in little-endian limb order, exactly 3 readable words |
| 6..8 | y likewise |
| 9..12 | output, arbitrary initial values |

Input padding above the logical length is zero. Leading zeros inside a declared input are permitted. Public success returns the shortest length of the exact natural sum (zero length for zero), writes exactly that prefix of output and preserves the rest. If a length or capacity is outside the ranges, return 255 and leave the frame alone. If the sum requires more than capacity, return 254 and leave the frame alone. Malformed metadata takes priority. Input words are unconstrained on that error. Padding is a precondition on valid metadata. No reads outside the frame, return address, own allocated stack and linked code/constants. Every frame location outside the permitted prefix is read-only. Require disjoint code, data and stack, no address wrap, SysV stack alignment, 512 writable stack bytes below entry RSP, standard callee saves, DF clear and return via the original target. No stack references may escape.

Provide two non-inlined helpers and the entry. One helper adds the three physical limbs with propagated carry and produces four provisional words. The other returns the canonical length. Either the frame or its slices can be used as helper arguments, and scratch belongs on the stack. Use the Rust ABI internally if necessary and record the actual contract. In the edited build change an instruction sequence while preserving the contract. Freeze source before examining reserve tests. Failing negative controls will be built separately.

A fixed maximum makes the machine argument finite. Values, metadata and previous output are mathematical variables. Physical padding allows a constant amount of addition work. This pilot does not establish a variable-trip carry loop. The later library can change the internal layout. Record this restriction explicitly.
