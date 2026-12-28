    .text
    .p2align 4
    .globl fold
    .type fold, %function
fold:
    stp x29, x30, [sp, #-48]!
    mov x29, sp
    stp x19, x20, [sp, #16]
    stp x21, x22, [sp, #32]
    mov x19, x0                 // scratch
    mov x20, x1                 // active span
    mov x21, x2                 // descriptor
    mov x22, x3                 // remaining
    cbz x22, .Lcommit
.Litem:
    ldr x4, [x21, #8]
    cbz x4, .Lnext
    cmp x20, x4
    b.hs .Lsum
.Lextend:
    str xzr, [x19, x20, lsl #3]
    add x20, x20, #1
    cmp x20, x4
    b.lo .Lextend
.Lsum:
    mov x0, x19
    mov x1, x19
    ldr x2, [x21]
    mov x3, x20
    bl step
    cbz x0, .Lnext
    str x0, [x19, x20, lsl #3]
    add x20, x20, #1
.Lnext:
    add x21, x21, #24
    subs x22, x22, #1
    b.ne .Litem
.Lcommit:
    mov x0, x20
    cbz x0, .Ldone
.Ltrim:
    sub x1, x0, #1
    ldr x2, [x19, x1, lsl #3]
    cbnz x2, .Ldone
    mov x0, x1
    cbnz x0, .Ltrim
.Ldone:
    ldp x21, x22, [sp, #32]
    ldp x19, x20, [sp, #16]
    ldp x29, x30, [sp], #48
    ret
    .size fold, .-fold
    .section .note.GNU-stack,"",%progbits
