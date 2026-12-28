    .text
    .p2align 4
    .globl publish
    .type publish, @function
publish:
    # All original inputs have been consumed into disjoint scratch.
    cmpq %rcx, %rsi
    jb .Loverflow
    movq %rcx, %rax
    movq %rdx, %rsi
    # SysV requires DF clear. Zero count touches neither array.
    rep movsq
    ret
.Loverflow:
    movq $-3, %rax
    ret
    .size publish, .-publish
    .section .note.GNU-stack,"",@progbits
