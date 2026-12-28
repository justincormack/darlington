.macro begin name
.globl \name
.type \name, %function
\name:
.endm
.macro end name
    ret
.size \name, .-\name
.endm
.text
begin adc64
    cmp x2, #1
    adcs x0, x0, x1
    str x0, [x3]
    cset x0, cs
end adc64

begin hi64
    umulh x0, x0, x1
end hi64

begin lz64
    clz x0, x0
end lz64

begin mix64
    umulh x0, x0, x1
    clz x1, x1
    add x0, x0, x1
end mix64

begin words64
    cmp x4, #1
    cbz x3, .Ldone
.Lbody:
    ldr x5, [x1], #8
    ldr x6, [x2], #8
    adcs x5, x5, x6
    str x5, [x0], #8
    sub x3, x3, #1
    cbnz x3, .Lbody
.Ldone:
    cset x0, cs
end words64
.section .note.GNU-stack,"",%progbits
