    .text
    .p2align 4
    .globl step
    .type step, %function
step:
    // x0 = d, x1 = a, x2 = b, x3 = n, x4 = m
    adds x5, xzr, xzr          // i = 0, C = 0
    cbz x4, .Lcheck
.Lboth:
    ldr x6, [x1, x5, lsl #3]
    ldr x7, [x2, x5, lsl #3]
    adcs x6, x6, x7
    str x6, [x0, x5, lsl #3]
    add x5, x5, #1
    sub x3, x3, #1
    sub x4, x4, #1
    cbnz x4, .Lboth
.Lcheck:
    cbz x3, .Ldone
.Ltail:
    ldr x6, [x1, x5, lsl #3]
    adcs x6, x6, xzr
    str x6, [x0, x5, lsl #3]
    add x5, x5, #1
    sub x3, x3, #1
    cbnz x3, .Ltail
.Ldone:
    adc x0, xzr, xzr
    ret
    .size step, .-step
    .section .note.GNU-stack,"",%progbits
