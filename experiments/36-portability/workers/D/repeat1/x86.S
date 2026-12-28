    .text
    .p2align 4
    .globl publish
    .type publish, @function
publish:
    # All operand reads have finished. Scratch is disjoint from out.
    cmpq %rsi, %rcx
    ja .Loverflow
    movq %rcx, %rax
    movq %rdx, %rsi
    rep movsq                    # SysV clears DF on entry, zero count is safe
    ret
.Loverflow:
    movq $-3, %rax
    ret
    .size publish, .-publish
    .section .note.GNU-stack,"",@progbits
