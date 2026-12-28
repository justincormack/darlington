    .text
    .p2align 4
    .globl step
    .type step, %function
step:
    // x0, x1 and x2 advance with the prefix. x3 and x4 count words left.
    // Non-setting control instructions preserve carry through both joins.
    cmn xzr, xzr
.Lgate:
    sub x5, x4, #4
    tbnz x5, #63, .Lpartial     // unsigned borrow iff x4 < 4 on this domain
    .irp off,0,16
    ldr x6, [x1, #\off]
    ldr x7, [x2, #\off]
    ldr x8, [x1, #(\off+8)]
    ldr x9, [x2, #(\off+8)]
    adcs x6, x6, x7
    adcs x8, x8, x9
    str x6, [x0, #\off]
    str x8, [x0, #(\off+8)]
    .endr
    add x0, x0, #32
    add x1, x1, #32
    add x2, x2, #32
    sub x3, x3, #4
    mov x4, x5
    b .Lgate
.Lpartial:
    cbz x4, .Lcheck
.Lboth:
    ldr x6, [x1], #8
    ldr x7, [x2], #8
    adcs x6, x6, x7
    str x6, [x0], #8
    sub x3, x3, #1
    sub x4, x4, #1
    cbnz x4, .Lboth
.Lcheck:
    cbz x3, .Ldone
.Ltail:
    ldr x6, [x1], #8
    adcs x6, x6, xzr
    str x6, [x0], #8
    sub x3, x3, #1
    cbnz x3, .Ltail
.Ldone:
    adc x0, xzr, xzr
    ret
    .size step, .-step
    .section .note.GNU-stack,"",%progbits
