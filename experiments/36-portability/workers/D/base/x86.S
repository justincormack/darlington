    .text
    .p2align 4
    .globl step
    .type step, @function
step:
    # RDI = d, RSI = a, RDX = b, RCX = n, R8 = m
    xorl %eax, %eax
    xorl %r9d, %r9d
    testq %r8, %r8             # initial CF = 0
    jz .Lcheck
    .p2align 4
.Lboth:
    movq (%rsi,%r9,8), %r10
    adcq (%rdx,%r9,8), %r10
    movq %r10, (%rdi,%r9,8)
    incq %r9
    decq %rcx
    decq %r8
    jnz .Lboth
.Lcheck:
    # Check n-i while preserving CF.
    incq %rcx
    decq %rcx
    jz .Ldone
    .p2align 4
.Ltail:
    movq (%rsi,%r9,8), %r10
    adcq %rax, %r10
    movq %r10, (%rdi,%r9,8)
    incq %r9
    decq %rcx
    jnz .Ltail
.Ldone:
    adcq %rax, %rax
    ret
    .size step, .-step
    .section .note.GNU-stack,"",@progbits
