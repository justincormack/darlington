.text
.globl step
.type step,%function
step:
    mov x5, xzr
    mov x6, xzr
.Ltest:
    cmp x5, x3
    b.eq .Ldone
    ldr x7, [x1,x5,lsl #3]
    mov x8, xzr
    cmp x5, x4
    b.hs .Ltail
    ldr x8, [x2,x5,lsl #3]
.Ltail:
    cmp x6, #1
    adcs x7, x7, x8
    cset x6, cs
    str x7, [x0,x5,lsl #3]
    add x5, x5, #1
    b .Ltest
.Ldone:
    mov x0, x6
    ret
.size step,.-step
.section .note.GNU-stack,"",%progbits
