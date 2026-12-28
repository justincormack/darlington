    .text
    .p2align 4
    .globl step
    .type step, @function
step:
    xorl %eax, %eax
    xorl %r9d, %r9d
    cmpq $6, %r8
    jae .Lgate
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
    .irp offset,0,16,32
    movq \offset(%rsi,%r9,8), %r10
    movq 8+\offset(%rsi,%r9,8), %r11
    adcq \offset(%rdx,%r9,8), %r10
    adcq 8+\offset(%rdx,%r9,8), %r11
    movq %r10, \offset(%rdi,%r9,8)
    movq %r11, 8+\offset(%rdi,%r9,8)
    .endr
    setc %al
    leaq 6(%r9), %r9
    leaq -6(%rcx), %rcx
.Lgate:
    subq $6, %r8
    jae .Lblock
    # Undo the failed subtraction and test the remainder, keeping CF.
    btq $0, %rax
    movl $0, %eax
    leaq 7(%r8), %r8
    decq %r8
    jnz .Lboth
    jmp .Lcheck
    .size step, .-step
    .section .note.GNU-stack,"",@progbits
