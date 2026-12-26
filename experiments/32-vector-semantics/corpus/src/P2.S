.intel_syntax noprefix

# rdi points at the current word. The previous word is available at -8
# except for the very first vector, which is handled separately.
.macro DIFF dst, off
    vmovdqa \dst, YMMWORD PTR [rdi+\off]
    vpxor   \dst, \dst, YMMWORD PTR [rdi+\off-8]
.endm

# Bitwise full adder. Update a with the sum and write the carry to hi.
# Clobbers b and ymm10.
.macro CSA hi, a, b, c
    vpxor ymm10, \a, \b
    vpand \hi, \a, \b
    vpand \b, ymm10, \c
    vpxor \a, ymm10, \c
    vpor  \hi, \hi, \b
.endm

.macro PAIR hi, off
    DIFF ymm8, \off
    DIFF ymm9, (\off+32)
    CSA \hi, ymm0, ymm8, ymm9
.endm

.macro QUAD hi, off
    PAIR ymm11, \off
    PAIR ymm12, (\off+64)
    CSA \hi, ymm1, ymm11, ymm12
.endm

# The low and high lookup tables give 4+popcnt and 4-popcnt.
# Their unsigned absolute difference is the byte population count.
.macro LOOKUP reg
    vpsrlw  ymm10, \reg, 4
    vpand   \reg, \reg, ymm5
    vpand   ymm10, ymm10, ymm5
    vpshufb \reg, ymm6, \reg
    vpshufb ymm10, ymm7, ymm10
.endm

.macro COUNTQ reg
    LOOKUP \reg
    vpsadbw \reg, \reg, ymm10
.endm

.macro COUNTB reg
    LOOKUP \reg
    vpsubb \reg, \reg, ymm10
.endm

.text
.p2align 5
.globl worker
.type worker,@function
worker:
    xor eax, eax
    cmp rsi, 20
    jb .Lsmall

    vmovdqa ymm5, YMMWORD PTR [rip+.Lmask]
    vmovdqa ymm6, YMMWORD PTR [rip+.Lplus]
    vmovdqa ymm7, YMMWORD PTR [rip+.Lminus]
    vpxor ymm4, ymm4, ymm4
    vpxor ymm0, ymm0, ymm0
    test dil, 24
    jnz .Lpeel

    # Pair x[0..3] with x[0,0,1,2], giving zero in the first lane.
    vmovdqa ymm8, YMMWORD PTR [rdi]
    vpermq ymm9, ymm8, 0x90
    vpxor ymm8, ymm8, ymm9
.Lready:
    cmp rsi, 64
    jb .Lfour_ready
    vpxor ymm1, ymm1, ymm1
    vpxor ymm2, ymm2, ymm2
    vpxor ymm3, ymm3, ymm3
    jmp .Lfirst

.p2align 5
.Lbulk:
    DIFF ymm8, 0
.Lfirst:
    # Persistent bit planes ymm0..3 hold counts modulo 16.
    DIFF ymm9, 32
    CSA ymm11, ymm0, ymm8, ymm9
    PAIR ymm12, 64
    CSA ymm13, ymm1, ymm11, ymm12
    QUAD ymm14, 128
    CSA ymm15, ymm2, ymm13, ymm14
    QUAD ymm13, 256
    QUAD ymm14, 384
    CSA ymm11, ymm2, ymm13, ymm14
    CSA ymm12, ymm3, ymm15, ymm11
    COUNTQ ymm12
    vpaddq ymm4, ymm4, ymm12
    add rdi, 512
    sub rsi, 64
    cmp rsi, 64
    jae .Lbulk

    # Restore weights of the carry total and the four remaining planes.
    vpsllq ymm4, ymm4, 4
    COUNTQ ymm3
    COUNTQ ymm2
    COUNTQ ymm1
    COUNTQ ymm0
    vpsllq ymm3, ymm3, 3
    vpsllq ymm2, ymm2, 2
    vpsllq ymm1, ymm1, 1
    vpaddq ymm4, ymm4, ymm3
    vpaddq ymm2, ymm2, ymm1
    vpaddq ymm4, ymm4, ymm0
    vpaddq ymm4, ymm4, ymm2
    cmp rsi, 4
    jb .Lreduce
    vpxor ymm0, ymm0, ymm0
    cmp rsi, 16
    jb .Lone

    # Fewer than 16 vectors remain, so byte sums fit without overflow.
.p2align 4
.Lfour:
    DIFF ymm8, 0
.Lfour_ready:
    DIFF ymm9, 32
    DIFF ymm11, 64
    DIFF ymm12, 96
    COUNTB ymm8
    COUNTB ymm9
    COUNTB ymm11
    COUNTB ymm12
    vpaddb ymm8, ymm8, ymm9
    vpaddb ymm11, ymm11, ymm12
    vpaddb ymm8, ymm8, ymm11
    vpaddb ymm0, ymm0, ymm8
    add rdi, 128
    sub rsi, 16
    cmp rsi, 16
    jae .Lfour
    cmp rsi, 4
    jb .Lbytes
.Lone:
    DIFF ymm8, 0
    COUNTB ymm8
    vpaddb ymm0, ymm0, ymm8
    add rdi, 32
    sub rsi, 4
    cmp rsi, 4
    jae .Lone
.Lbytes:
    vpxor ymm1, ymm1, ymm1
    vpsadbw ymm0, ymm0, ymm1
    vpaddq ymm4, ymm4, ymm0
.Lreduce:
    vextracti128 xmm1, ymm4, 1
    vpaddq xmm4, xmm4, xmm1
    vpsrldq xmm1, xmm4, 8
    vpaddq xmm4, xmm4, xmm1
    vmovq rdx, xmm4
    add rax, rdx
    vzeroupper
    test rsi, rsi
    jz .Lret
    sub rdi, 8
    mov r8, QWORD PTR [rdi]
    jmp .Ltail

.Lpeel:
    # Leave the last prefix word as the predecessor of the aligned block.
    mov r8, QWORD PTR [rdi]
    add rdi, 8
    dec rsi
    test dil, 24
    jz .Laligned
.Lprefix:
    mov r9, QWORD PTR [rdi]
    xor r8, r9
    popcnt r8, r8
    add rax, r8
    mov r8, r9
    add rdi, 8
    dec rsi
    test dil, 24
    jnz .Lprefix
.Laligned:
    DIFF ymm8, 0
    jmp .Lready

.p2align 4
.Lsmall:
    sub rsi, 1
    jbe .Lret
    mov r8, QWORD PTR [rdi]
    cmp rsi, 4
    jb .Ltail
.Lscalar:
    mov r9, QWORD PTR [rdi+8]
    xor r8, r9
    popcnt r8, r8
    add rax, r8
    mov r8, QWORD PTR [rdi+16]
    xor r9, r8
    popcnt r9, r9
    add rax, r9
    mov r9, QWORD PTR [rdi+24]
    xor r8, r9
    popcnt r8, r8
    add rax, r8
    mov r8, QWORD PTR [rdi+32]
    xor r9, r8
    popcnt r9, r9
    add rax, r9
    add rdi, 32
    sub rsi, 4
    cmp rsi, 4
    jae .Lscalar
    test rsi, rsi
    jz .Lret
.Ltail:
    mov r9, QWORD PTR [rdi+8]
    xor r8, r9
    popcnt r8, r8
    add rax, r8
    dec rsi
    jz .Lret
    mov r8, QWORD PTR [rdi+16]
    xor r9, r8
    popcnt r9, r9
    add rax, r9
    dec rsi
    jz .Lret
    xor r8, QWORD PTR [rdi+24]
    popcnt r8, r8
    add rax, r8
.Lret:
    ret
.size worker,.-worker

.section .rodata
.p2align 5
.Lmask:
    .fill 32,1,15
.Lplus:
    .rept 2
    .byte 4,5,5,6,5,6,6,7,5,6,6,7,6,7,7,8
    .endr
.Lminus:
    .rept 2
    .byte 4,3,3,2,3,2,2,1,3,2,2,1,2,1,1,0
    .endr
.section .note.GNU-stack,"",@progbits
