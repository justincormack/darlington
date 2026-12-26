.intel_syntax noprefix

/* Add three bit planes. Keep the parity in a and the carry in hi.
   b is scratch after its two uses. */
.macro CSA hi, a, b, c
    vpxor   \hi, \a, \b
    vpand   \b, \a, \b
    vpxor   \a, \hi, \c
    vpand   \hi, \hi, \c
    vpor    \hi, \hi, \b
.endm

/* Eight adjacent differences, folded into the ones plane. */
.macro PAIR out, off
    vmovdqu ymm14, YMMWORD PTR [rdi + \off]
    vmovdqu ymm15, YMMWORD PTR [rdi + \off + 32]
    vpxor   ymm14, ymm14, YMMWORD PTR [rdi + \off + 8]
    vpxor   ymm15, ymm15, YMMWORD PTR [rdi + \off + 40]
    CSA     \out, ymm0, ymm14, ymm15
.endm

.macro GROUP out, off
    PAIR    ymm8, \off
    PAIR    ymm9, \off+64
    CSA     \out, ymm1, ymm8, ymm9
.endm

/* Map each byte to 4 + popcount(low) and 4 - popcount(high).
   Their unsigned absolute difference is the desired count. */
.macro NIBBLES x, y
    vpsrlw  \y, \x, 4
    vpand   \x, \x, ymm5
    vpand   \y, \y, ymm5
    vpshufb \x, ymm6, \x
    vpshufb \y, ymm7, \y
.endm

.macro FOLD plane
    vpaddq  ymm4, ymm4, ymm4
    NIBBLES \plane, ymm9
    vpsadbw \plane, \plane, ymm9
    vpaddq  ymm4, ymm4, \plane
.endm

.macro DIRECT off
    vmovdqu ymm8, YMMWORD PTR [rdi + \off]
    vpxor   ymm8, ymm8, YMMWORD PTR [rdi + \off + 8]
    NIBBLES ymm8, ymm9
    vpaddb  ymm0, ymm0, ymm8
    vpaddb  ymm1, ymm1, ymm9
.endm

.text
.p2align 5
.globl worker
.type worker,@function
worker:
    xor     eax, eax
    cmp     rsi, 1
    jbe     .Lreturn
    dec     esi
    /* esi counts remaining pairs. rdi points to the first left word. */
    cmp     esi, 8
    jb      .Lsmall

    vmovdqa ymm5, YMMWORD PTR [rip + .Lmask]
    vmovdqa ymm6, YMMWORD PTR [rip + .Lplus]
    vmovdqa ymm7, YMMWORD PTR [rip + .Lminus]
    vpxor   xmm4, xmm4, xmm4
    cmp     esi, 64
    jb      .Ldirect

    vpxor   xmm0, xmm0, xmm0
    vpxor   xmm1, xmm1, xmm1
    vpxor   xmm2, xmm2, xmm2
    vpxor   xmm3, xmm3, xmm3

    /* ymm0..3 hold the ones through eights across iterations.
       Only the sixteens need a population count inside the loop. */
.p2align 5
.Lblock:
    GROUP   ymm10, 0
    GROUP   ymm11, 128
    CSA     ymm12, ymm2, ymm10, ymm11
    GROUP   ymm10, 256
    GROUP   ymm11, 384
    CSA     ymm13, ymm2, ymm10, ymm11
    CSA     ymm8, ymm3, ymm12, ymm13

    NIBBLES ymm8, ymm9
    vpsadbw ymm8, ymm8, ymm9
    vpaddq  ymm4, ymm4, ymm8
    add     rdi, 512
    sub     esi, 64
    cmp     esi, 64
    jae     .Lblock

    FOLD    ymm3
    FOLD    ymm2
    FOLD    ymm1
    FOLD    ymm0
    cmp     esi, 4
    jb      .Lreduce

    /* At most 15 vectors, so each byte sum is at most 15*8. */
.Ldirect:
    vpxor   xmm0, xmm0, xmm0
    vpxor   xmm1, xmm1, xmm1
    cmp     esi, 8
    jb      .Lfour
.p2align 4
.Leight:
    DIRECT  0
    DIRECT  32
    add     rdi, 64
    sub     esi, 8
    cmp     esi, 8
    jae     .Leight
    test    esi, 4
    jz      .Lsum
.Lfour:
    DIRECT  0
    add     rdi, 32
    sub     esi, 4
.Lsum:
    vpsadbw ymm0, ymm0, ymm1
    vpaddq  ymm4, ymm4, ymm0
.Lreduce:
    vextracti128 xmm0, ymm4, 1
    vpaddq  xmm4, xmm4, xmm0
    vpsrldq xmm0, xmm4, 8
    vpaddq  xmm4, xmm4, xmm0
    vmovq   rax, xmm4
    vzeroupper
    test    esi, esi
    jz      .Lreturn

.Llast:
    mov     rdx, QWORD PTR [rdi]
    mov     rcx, QWORD PTR [rdi + 8]
    xor     rdx, rcx
    popcnt  rdx, rdx
    add     rax, rdx
    cmp     esi, 1
    je      .Lreturn
    mov     rdx, QWORD PTR [rdi + 16]
    xor     rcx, rdx
    popcnt  rcx, rcx
    add     rax, rcx
    cmp     esi, 2
    je      .Lreturn
    xor     rdx, QWORD PTR [rdi + 24]
    popcnt  rdx, rdx
    add     rax, rdx
.Lreturn:
    ret

.p2align 4
.Lsmall:
    cmp     esi, 4
    jb      .Llast
    mov     rax, QWORD PTR [rdi]
    mov     rdx, QWORD PTR [rdi + 8]
    mov     rcx, QWORD PTR [rdi + 16]
    mov     r8, QWORD PTR [rdi + 24]
    xor     rax, rdx
    xor     rdx, rcx
    xor     rcx, r8
    xor     r8, QWORD PTR [rdi + 32]
    popcnt  rax, rax
    popcnt  rdx, rdx
    popcnt  rcx, rcx
    popcnt  r8, r8
    add     rax, rdx
    add     rcx, r8
    add     rax, rcx
    add     rdi, 32
    sub     esi, 4
    jnz     .Llast
    ret
.size worker,.-worker

.section .rodata
.p2align 5
.Lmask:
    .fill 32, 1, 15
.Lplus:
    .rept 2
    .byte 4,5,5,6,5,6,6,7,5,6,6,7,6,7,7,8
    .endr
.Lminus:
    .rept 2
    .byte 4,3,3,2,3,2,2,1,3,2,2,1,2,1,1,0
    .endr
.section .note.GNU-stack,"",@progbits
