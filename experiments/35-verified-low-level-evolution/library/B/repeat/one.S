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

        .p2align 4
        .globl poly
        .type poly, @function
poly:
        movq    (%rdi), %r8
        movq    8(%rdi), %r9
        movq    16(%rdi), %rax
        movq    24(%rdi), %r10
        movq    %rax, %rcx
        mulq    %r8
        imulq   %r8, %r10
        imulq   %r9, %rcx
        addq    %rdx, %r10
        addq    %rcx, %r10
        addq    32(%rdi), %rax
        adcq    40(%rdi), %r10  # r10:rax = a*x+b
        movq    %rax, %rcx
        mulq    %r8
        imulq   %r9, %rcx
        imulq   %r8, %r10
        addq    %rcx, %rdx
        addq    %r10, %rdx
        addq    48(%rdi), %rax
        adcq    56(%rdi), %rdx  # rdx:rax = (a*x+b)*x+c
        ret
        .size poly, .-poly

        .section .note.GNU-stack,"",@progbits
