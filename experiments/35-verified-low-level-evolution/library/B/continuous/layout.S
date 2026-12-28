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

        # Export t from first stage to private high-word-first pair.
        # Public t = RAX + 2^64 * RDX. R10 is caller-saved scratch.
        movq    %rax, %r10
        movq    %rdx, %rax
        movq    %r10, %rdx
        # Private invariant here: (RAX,RDX) = (t.hi,t.lo), i.e.
        # t = 2^64 * RAX + RDX mod 2^128. x remains in R9:R8.
        # Import this pair into the next stage's low-first accumulator.
        movq    %rax, %r10
        movq    %rdx, %rax
        movq    %r10, %rdx
        # Restored (RAX,RDX) = (t.lo,t.hi), including either zero limb.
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

        .section .note.GNU-stack,"",@progbits
