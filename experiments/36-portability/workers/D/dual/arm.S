    .text
    .p2align 4
    .globl seed
    .type seed, %function
seed:
    // x0 = d, x1 = a, x2 = n, x3 = copied, x4 = length
    mov x3, xzr
    mov x4, xzr
    cbz x2, .Ldone
.Lcopy:
    ldr x5, [x1, x3, lsl #3]
    str x5, [x0, x3, lsl #3]
    add x3, x3, #1
    cmp x5, #0
    csel x4, x3, x4, ne
    cmp x3, x2
    b.lo .Lcopy
.Ldone:
    mov x0, x4
    ret
    .size seed, .-seed
    .section .note.GNU-stack,"",%progbits
