        .text

        .p2align 4
        .globl vlen
        .type vlen, @function
vlen:
        xorl    %eax, %eax
        cmpq    $0, (%rdi)
        setne   %al
        movl    $2, %ecx
        cmpq    $0, 8(%rdi)
        cmovne  %rcx, %rax
        ret
        .size vlen, .-vlen

        .p2align 4
        .globl vcmp
        .type vcmp, @function
vcmp:
        xorl    %eax, %eax
        movq    (%rdi), %rcx
        movq    8(%rdi), %rdx
        movq    16(%rdi), %r8
        movq    24(%rdi), %r9
        # Compare the low limbs only if the high limbs are equal.
        cmpq    %r9, %rdx
        cmovne  %rdx, %rcx
        cmovne  %r9, %r8
        cmpq    %r8, %rcx
        seta    %al
        sbbq    $-1, %rax       # greater + 1 - less
        ret
        .size vcmp, .-vcmp

        .p2align 4
        .globl vadd
        .type vadd, @function
vadd:
        movq    (%rdi), %rax
        movq    8(%rdi), %rdx
        addq    16(%rdi), %rax
        adcq    24(%rdi), %rdx
        ret
        .size vadd, .-vadd

        .p2align 4
        .globl vsub
        .type vsub, @function
vsub:
        movq    (%rdi), %rax
        movq    8(%rdi), %rdx
        subq    16(%rdi), %rax
        sbbq    24(%rdi), %rdx
        ret
        .size vsub, .-vsub

        # Multiply %rdx:%rax by %r9:%r8 modulo 2^128, preserving %r9:%r8.
        # The two cross products contribute only their low halves.
        .macro mul_pair
        movq    %rax, %rcx
        imulq   %r8, %rdx
        imulq   %r9, %rcx
        addq    %rdx, %rcx
        mulq    %r8
        addq    %rcx, %rdx
        .endm

        .p2align 4
        .globl vmul
        .type vmul, @function
vmul:
        movq    (%rdi), %rax
        movq    8(%rdi), %rdx
        movq    16(%rdi), %r8
        movq    24(%rdi), %r9
        mul_pair
        ret
        .size vmul, .-vmul

        # Accumulator %rdx:%rax = accumulator * %r9:%r8 + p[off/16].
        # Preserve x in %r9:%r8 across both Horner stages. The low
        # carry enters the high limb once. Discard overflow modulo 2^128.
        .macro madd_pair off
        mul_pair
        addq    \off(%rdi), %rax
        adcq    \off+8(%rdi), %rdx
        .endm

        .p2align 4
        .globl poly
        .type poly, @function
poly:
        movq    (%rdi), %r8
        movq    8(%rdi), %r9
        movq    16(%rdi), %rax
        movq    24(%rdi), %rdx
        madd_pair 32             # a*x + b
        madd_pair 48             # (a*x + b)*x + c
        ret
        .size poly, .-poly

        .p2align 4
        .globl vmadd
        .type vmadd, @function
vmadd:
        movq    (%rdi), %rax     # u
        movq    8(%rdi), %rdx
        movq    16(%rdi), %r8    # v
        movq    24(%rdi), %r9
        madd_pair 32             # u*v + w
        ret
        .size vmadd, .-vmadd

        # uint64_t add_into(V *p, uint64_t *out, uint64_t cap)
        # Caller supplies two readable aligned pairs and two aligned writable
        # output words, all separate from code, private frames and return slots.
        # out equals the base of p or is disjoint from both pairs. Pass raw
        # pointers without restrict or conflicting live references. No races.
        .p2align 4
        .globl add_into
        .type add_into, @function
add_into:
        movl    $255, %eax
        cmpq    $2, %rdx
        ja      .Ldone

        # Consume both initial operands before any store, including in place.
        movq    (%rdi), %rcx
        movq    8(%rdi), %r8
        addq    16(%rdi), %rcx
        adcq    24(%rdi), %r8   # high word, discard carry out
        jnz     .Ltwo           # ZF from adc refers to high word alone

        xorl    %eax, %eax
        testq   %rcx, %rcx
        jz      .Ldone
        testq   %rdx, %rdx
        jz      .Lshort
        movl    $1, %eax
        movq    %rcx, (%rsi)
        ret

.Ltwo:
        cmpq    $2, %rdx
        jne     .Lshort
        movl    $2, %eax
        movq    %rcx, (%rsi)
        movq    %r8, 8(%rsi)
        ret

.Lshort:
        movl    $254, %eax
.Ldone:
        ret
        .size add_into, .-add_into

        .section .note.GNU-stack,"",@progbits
