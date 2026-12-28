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
        movq    24(%rdi), %rdx
        # Short path iff x.hi=0 and x.lo<=1, independent of a,b,c.
        testq   %r9, %r9
        jne     .Lfull
        cmpq    $1, %r8
        ja      .Lfull
        # -x.lo selects zero or all ones. The masked sum is (a*x+b)*x,
        # either 0 or a+b. Final ADD/ADC adds c modulo 2^128.
        negq    %r8
        addq    32(%rdi), %rax
        adcq    40(%rdi), %rdx
        andq    %r8, %rax
        andq    %r8, %rdx
        addq    48(%rdi), %rax
        adcq    56(%rdi), %rdx
        ret
.Lfull:
        mul_pair
        addq    32(%rdi), %rax
        adcq    40(%rdi), %rdx  # a*x + b
        mul_pair
        addq    48(%rdi), %rax
        adcq    56(%rdi), %rdx  # (a*x + b)*x + c
        ret
        .size poly, .-poly

        .section .note.GNU-stack,"",@progbits
