// Linux AAPCS64, unsigned two-word values. x0 points to consecutive pairs.
        .text
        .macro entry name
        .p2align 4
        .global \name
        .type \name, %function
\name:
        .endm

        entry vlen
        ldp x3, x4, [x0]
        mov x5, #2
        cmp x3, #0
        cset x0, ne
        cmp x4, #0
        csel x0, x5, x0, ne
        ret
        .size vlen, .-vlen

        entry vcmp
        ldp x3, x4, [x0]
        ldp x5, x6, [x0, #16]
        // Compare low limbs only on equal high limbs.
        cmp x4, x6
        csel x3, x4, x3, ne
        csel x5, x6, x5, ne
        cmp x3, x5
        cset x0, hs
        cinc x0, x0, hi
        ret
        .size vcmp, .-vcmp

        entry vadd
        ldp x3, x4, [x0]
        ldp x5, x6, [x0, #16]
        adds x0, x3, x5
        adc x1, x4, x6
        ret
        .size vadd, .-vadd

        entry vsub
        ldp x3, x4, [x0]
        ldp x5, x6, [x0, #16]
        subs x0, x3, x5
        sbc x1, x4, x6
        ret
        .size vsub, .-vsub

        // x4:x3 * x6:x5 -> x1:x7. Discard multiples of 2^128.
        .macro product
        umulh x1, x3, x5
        mul x7, x3, x5
        madd x1, x4, x5, x1
        madd x1, x3, x6, x1
        .endm

        entry vmul
        ldp x3, x4, [x0]
        ldp x5, x6, [x0, #16]
        product
        mov x0, x7
        ret
        .size vmul, .-vmul

        // Keep x6:x5 unchanged between the two Horner stages.
        .macro step off, low, high
        ldp x8, x9, [x0, #\off]
        product
        adds \low, x7, x8
        adc \high, x1, x9
        .endm

        entry vmadd
        ldp x3, x4, [x0]
        ldp x5, x6, [x0, #16]
        step 32, x0, x1
        ret
        .size vmadd, .-vmadd

        entry poly
        ldp x5, x6, [x0]
        ldp x3, x4, [x0, #16]
        step 32, x3, x4
        step 48, x0, x1
        ret
        .size poly, .-poly

        entry add_into
        cmp x2, #2
        b.hi .Lbad
        // Load both operands before either output word changes.
        ldp x3, x4, [x0]
        ldp x5, x6, [x0, #16]
        adds x3, x3, x5
        adc x4, x4, x6
        mov x5, #2
        cmp x3, #0
        cset x0, ne
        cmp x4, #0
        csel x0, x5, x0, ne
        cmp x0, x2
        b.hi .Lshort
        cbz x0, .Ldone
        str x3, [x1]
        cbz x4, .Ldone
        str x4, [x1, #8]
.Ldone:
        ret
.Lshort:
        mov x0, #254
        ret
.Lbad:
        mov x0, #255
        ret
        .size add_into, .-add_into
        .section .note.GNU-stack,"",%progbits
