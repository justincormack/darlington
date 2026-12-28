.text
.globl step
.type step, %function
step:
    mov x6, xzr
    adds xzr, xzr, xzr
    mov x5, x4
    cbz x5, .Lsplit
.Lpair:
    ldr x7, [x1], #8
    ldr x8, [x2], #8
    adcs x7, x7, x8
    str x7, [x0], #8
    sub x5, x5, #1
    cbnz x5, .Lpair
.Lsplit:
    sub x3, x3, x4
    cbz x3, .Ldone
.Ltail:
    ldr x7, [x1], #8
    adcs x7, x7, xzr
    str x7, [x0], #8
    sub x3, x3, #1
    cbnz x3, .Ltail
.Ldone:
    cinc x0, x6, cs
    ret
.size step, .-step
.section .note.GNU-stack,"",%progbits
