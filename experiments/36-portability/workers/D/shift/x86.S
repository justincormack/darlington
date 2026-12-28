    .text
    .p2align 4
    .globl step
    .type step, @function
step:
    xorl %eax, %eax
    xorl %r9d, %r9d
    testq $-16, %r8
    jnz .Lblock
    testq %r8, %r8
    jz .Lcheck
.Lboth:
    movq (%rsi,%r9,8), %r10
    adcq (%rdx,%r9,8), %r10
    movq %r10, (%rdi,%r9,8)
    incq %r9
    decq %rcx
    decq %r8
    jnz .Lboth
.Lcheck:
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
    .p2align 4
.Lblock:
    btq $0, %rax
    .irp offset,0,8,16,24
    movq \offset(%rsi,%r9,8), %r10
    adcq \offset(%rdx,%r9,8), %r10
    movq %r10, \offset(%rdi,%r9,8)
    .endr
    setc %al
    leaq 4(%r9), %r9
    leaq -4(%rcx), %rcx
    subq $4, %r8
.Ltest:
    cmpq $4, %r8
    jae .Lblock
    btq $0, %rax
    movl $0, %eax
    incq %r8
    decq %r8
    jnz .Lboth
    jmp .Lcheck
    .size step, .-step
    .section .note.GNU-stack,"",@progbits
