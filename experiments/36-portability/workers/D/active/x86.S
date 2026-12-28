    .text
    .p2align 4
    .globl fold
    .type fold, @function
fold:
    pushq %rbx
    pushq %r12
    pushq %r13
    pushq %r14
    subq $8, %rsp
    movq %rdi, %rbx             # scratch
    movq %rsi, %r12             # active span
    movq %rdx, %r13             # descriptor
    movq %rcx, %r14             # remaining
    testq %r14, %r14
    jz .Lcommit
.Litem:
    movq 8(%r13), %r8
    testq %r8, %r8
    jz .Lnext
    cmpq %r8, %r12
    jae .Lsum
.Lextend:
    movq $0, (%rbx,%r12,8)
    incq %r12
    cmpq %r8, %r12
    jb .Lextend
.Lsum:
    movq %rbx, %rdi
    movq %rbx, %rsi
    movq (%r13), %rdx
    movq %r12, %rcx
    call step
    testq %rax, %rax
    jz .Lnext
    movq %rax, (%rbx,%r12,8)
    incq %r12
.Lnext:
    addq $24, %r13
    decq %r14
    jnz .Litem
.Lcommit:
    movq %r12, %rax
    testq %rax, %rax
    jz .Ldone
.Ltrim:
    cmpq $0, -8(%rbx,%rax,8)
    jne .Ldone
    decq %rax
    jnz .Ltrim
.Ldone:
    addq $8, %rsp
    popq %r14
    popq %r13
    popq %r12
    popq %rbx
    ret
    .size fold, .-fold
    .section .note.GNU-stack,"",@progbits
