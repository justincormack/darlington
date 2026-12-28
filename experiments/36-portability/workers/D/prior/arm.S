    .text
    .p2align 4
    .globl publish
    .type publish, %function
publish:
    // x0 = out, x1 = cap, x2 = scratch, x3 = len, x4 = copied
    cmp x1, x3
    b.lo .Loverflow
    mov x4, xzr
    cbz x3, .Ldone
.Lcopy:
    ldr x5, [x2, x4, lsl #3]
    str x5, [x0, x4, lsl #3]
    add x4, x4, #1
    cmp x4, x3
    b.lo .Lcopy
.Ldone:
    mov x0, x3
    ret
.Loverflow:
    mov x0, #-3
    ret
    .size publish, .-publish
    .section .note.GNU-stack,"",%progbits
