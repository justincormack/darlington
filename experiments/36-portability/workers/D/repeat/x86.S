    .text
    .p2align 4
    .globl publish
    .type publish, @function
publish:
    cmpq %rsi, %rcx
    ja .Loverflow
    xorl %eax, %eax
    testq %rcx, %rcx
    jz .Ldone
.Lcopy:
    movq (%rdx,%rax,8), %r8
    movq %r8, (%rdi,%rax,8)
    incq %rax
    cmpq %rcx, %rax
    jb .Lcopy
.Ldone:
    ret
.Loverflow:
    movq $-3, %rax
    ret
    .size publish, .-publish
    .section .note.GNU-stack,"",@progbits
