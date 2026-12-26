# Independent designations and state cross-check

These are evaluator hypotheses for checking applications. Author packets should receive just the designated region, contract and logical progression. [Regions](regions.csv) gives byte offsets in hexadecimal from the actual symbol entry to the first instruction and the terminating conditional branch, inclusive. k is decimal. Use the principal bulk group, even with a difficult representation or a scalarized lowering. Smaller cleanup paths are separate obligations. [states.py](states.py) implements concrete checks of the physical maps below independently of author tools.

Let X be the full buffer address, W(j) = X+8j, i the number of contributions committed at the header, m the number to be processed. Admissible i starts at zero except as stated and advances by k. Require i+k ≤ m. The step must leave the same map with i replaced by i+k and take the continuation exactly if i+2k ≤ m. Values that go dead on exit may be recovered by cleanup as specified below. Use the contract's disjoint buffers, nonwrapping addresses, 8-byte natural input alignment and live ABI state. The source of stronger internal alignment must be shown at function scope. A group cannot infer stronger caller guarantees. All registers outside the clobbered set, all constants, the return chain and all memory survive, except for the local stack writes specified below. Incoming status flags are immaterial. No designated block writes caller buffers. Read sets below denote allowable logical offsets, including repeated reads.

Use Yj for YMM register j, lane zero at the low end. Let S(Y) be the sum of its four unsigned 64-bit lanes, B(Y) the total number of set bits. For t planes L0…L(t−1) and high accumulator H, decode the state as

    A(H,L0,…,L(t−1)) = 2^t S(H) + Σ 2^j B(Lj).

All sums are modulo 2^64. Require only the appropriate decoded collective prefix, with no per-lane historical assumption. The representation is inhabited for legal progress. An ordinary lane can hold the prefix. With planes, put the quotient by 2^t in one high lane and each low digit in bit zero of its plane. For the P1 variants the scalar can hold the prefix directly. For P2 choose the scalar prefix component zero in a local witness. This is weaker than the particular scalar prologue history. For table registers, M is byte 15 everywhere. T is the byte popcount of 0…15 repeated twice. U and D contain 4+T and 4−T respectively. Z is all zero. Table values at entry to a local step are premises. Establishing actual loads and provenance outside that region remains a separate claim.

## Adjacent differences

m = max(n−1,0). At the physical header the decoded sum is the prefix through i transitions. Intervals of words below include both endpoints. Every step requires all k adjacent differences, with the boundary obtained from memory or the carried lane.

| Key | Cursor and live cleanup state | Accumulation and constants | Read interval and continuation test |
| --- | --- | --- | --- |
| base | RDI=W(i), RSI=m−i, RDX=x[i] | RAX | i+1 only, JNE on DEC |
| R1 | RDI=X, RAX=i, RCX=m, R8=16⌊m/16⌋, RSI=W(R8), RDX=m%16, Y0[3]=x[i] | sum S(Y4)…S(Y7), Y1=Z, Y2=M, Y3=T | i+1…i+16, JNE on R8 versus updated RAX |
| R3 | RDI=X, RAX=W(i+17), RDX=⌊m/4⌋, R9=8⌊m/32⌋, R10=R9−i/4, RCX=m%4, R8=RDX%8, RSI=W(4R9), Y3[3]=x[i] | S(Y4)+S(Y5), Y1=M, Y2=T | i+1…i+32, JNE on updated R10 |
| P1 | RDI=W(i), RSI=m−i | RCX plus B of register pairs (10,6), (8,5), (7,9), (11,14) with weights 1,2,4,8 | i…i+128, JA on updated RSI versus 127 |
| P1v | RDI=W(i), RSI=m−i | RAX plus B of four 64-byte stack planes at RSP−128, −64, +0, +64 with weights 1,2,4,8 | i…i+128, JA on updated RSI versus 127 |
| P2 | RDI=W(i+1), 32-aligned, RSI=m−i, RAX preserved scalar component | RAX+A(Y4,Y0,Y1,Y2,Y3), Y5=M, Y6=U, Y7=D | i…i+64, JAE on updated RSI versus 64 |
| P3, P3v | RDI=X, RSI=n, RAX=W(i+1), RCX=m−i−32 | A(Y4,Y5,Y6,Y3), Y0=Z, Y1=M, Y2=T | i…i+32, JB exits on borrow from subtracting 32 from RCX |
| P4 | RDI=W(i), RSI=m−i | A(Y4,Y0,Y1,Y2,Y3), Y5=M, Y6=U, Y7=D | i…i+64, JAE on updated ESI versus 64 |
| P5, P5v | RDI=X, RSI=n, RDX=m, R8=i, RAX=64⌊m/64⌋, RCX=4⌊m/4⌋ | A(Y4,Y7,Y6,Y5,Y2), Y0=T, Y1=M, Y3=Z | i…i+64, JNE on updated R8 versus RAX |

* P1 spills and reloads 32 bytes at RSP−40 and RSP−72. Neither slot is live incoming. The group reads linked M and T sources at image offsets 0x3040 (4 bytes) and 0x3050 (16 bytes), requiring actual RIP-relative binding. P1v's 256-byte internal array is live incoming and writable. The inner scalar loop at +0x70 ranges over eight columns with RDX=0…7. Require its full execution as part of one outer step. P1v is a scalar main group.
* For P2 let d=(−X/8) mod 4. The steady header starts at i=63+d after the initialized first iteration. If d=0 the first vector includes a zero contribution. If d>0 there are d−1 peeled differences and 64 more in that iteration. RAX holds the separate peeled component through the bulk loop. The local step includes the aligned reload at +0x60. Proving the initialization and tail separately is essential.
* P3 and P3v start at i=31. Follow +0x178 through +0x187, jump to +0x60, then execute through +0x176. Continuing means falling through. Choosing this rotation keeps all reads within i…i+32 and avoids assuming a prefetched XOR. At exit RCX wraps and is dead. Cleanup recomputes its cursor from n. The first 31 differences and padded zero lane precede this steady header.
* R1 and R3 require the outgoing high carry lane, including at exit. R3's updated RAX is a machine integer, potentially beyond the object when dead. No memory right follows from it. Other pair loops can reload the shared word. P4's scalar result is overwritten by reduction. P5 preserves RDX for the post-reduction tail comparison.

## Scan

For a legal query j out of h, lo and hi are the ordered endpoints in bits. Let a=⌊lo/64⌋. Q1 and Q2 take b=⌊(hi−1)/64⌋, with a<b on this path, and handle both boundary words separately even for aligned endpoints. Batches and output remain untouched throughout each local group. Preserve their pointers and query state, including saved register slots. All scan groups read exactly the current k consecutive words from their logical sequence.

* Public vector counts words a through ⌊hi/64⌋−1, so m=⌊hi/64⌋−a. RDI=X, R14=a+i, R10=⌊hi/64⌋, RBX=a, R11=lo, R9=hi, RDX=q, RCX=h, RSI=j, R8=out. S(Y5) is the prefix. Y0=M, Y1=T, Y2=Z. Preserve Y3 and Y4. JBE compares a+i+8 with R10. Subtraction of the low excluded bits and addition of the partial final word come later.
* Q1 and Q1v use m=b−a−1. RDI=X, RDX=q, R8=out, RCX=h, RBX=b. Both decode A(Y4,Y6,Y7,Y5,Y3), with Y0=M, Y1=U, Y2=D. Q1 uses R14=W(a+1+i), R11=m−i, RAX=j, RSI=lo%64, R9=(−hi)%64, R10=x[a]. Q1v uses R15=W(a+1+i), R14=m−i, RSI=j, RAX=j+1, R9=lo%64, R10=(−hi)%64, R11=x[a]. JA compares the updated remaining word count with 63.
* Q2 takes 1…4 words off **each** side of the interior. Let L be the first strictly following 32-byte boundary after W(a+1), R the last strictly preceding one before W(b). Use the aligned middle [L,R) as the logical sequence with m=(R−L)/8. Let E be the mathematical count in the two peeled strips. Require A(Y4,Y0,Y1,Y2,Y3)−E equal to the middle prefix. This explicit offset accounts for the already counted suffix. A claim restricted to the unadjusted contiguous prefix of all interior words cannot directly handle Q2. RAX=L+8i, RSI=8(m−i−64), RDI=X, RDX=q+8j, RCX=q+8h, R8=out+4j (addresses in bytes), R11 counts the two boundary contributions. Y13=M, Y14=U, Y15=D. JAE tests no borrow on RSI−512. The wrapped counter on exit recovers the tail byte length by adding 512. The separate peel masks, 32-byte alignment, nonoverlap and exact edge treatment must be justified at function scope.

The sampled checks cover these roles and cumulative values on actual calls, with a single-query scan and two layouts per key. They cannot establish arbitrary-state induction, complete liveness, every table read, memory safety or the correctness of any unexecuted path.
