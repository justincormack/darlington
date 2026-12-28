# Fresh post-freeze leaf trials

Both first attempts passed without repairs. I used task.md, ../contract.md and ../repair/loop.py. The trial runner used CPU 1 and the checker ran under taskset on CPU 1. Original sources, equations and raw outputs are retained here.

In x86.S a single loop indexes by RBX, saved with push and restored with pop even on the empty path. R9 defaults to zero and receives b[i] only when i < m. BT restores the carry from RAX before ADC reads a[i]. SETB captures the next carry in AL while the upper bits remain zero. At +0xa, RBX = i < n and RAX = k, with all arguments unchanged.

In arm.S the first loop counts down X5 = m − i and advances all pointers. The second counts down X3 = n − i after i reaches m and advances only d and a. CMN clears C initially. SUB and CBNZ preserve C between ADCS instructions. CINC at +0x44 returns zero or one using X6 = 0. At +0x10 and +0x30, C = k. Both implementations read each input word before the corresponding store.

I inspected x86_64.asm and aarch64.asm from bench0 and recorded the offsets in x86.json and arm.json. Each ISA and layout passed 2,473,631 level 0 checks. The checker accepted all paths with n bounded by 4097.

| Source | Bytes | Feasible paths per layout | bench0 seconds | bench32 seconds |
| --- | ---: | ---: | ---: | ---: |
| x86.S | 48 | 6/6 | 0.237 | 0.235 |
| arm.S | 76 | 8/8 | 0.216 | 0.219 |

The .trial files hold build and test logs. The .proof and .32.proof files hold checker output for bench0 and bench32 respectively.
