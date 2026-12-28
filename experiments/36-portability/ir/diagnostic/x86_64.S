.macro begin name
.globl \name
.type \name, @function
\name:
.endm
.macro end name
    ret
.size \name, .-\name
.endm
.text
begin adc64
    xorl %eax, %eax
    negb %dl
    adcq %rsi, %rdi
    movq %rdi, (%rcx)
    setc %al
end adc64

begin hi64
    movq %rdi, %rax
    mulq %rsi
    movq %rdx, %rax
end hi64

begin lz64
    movq $-1, %rdx
    bsrq %rdi, %rdi
    cmovzq %rdx, %rdi
    movl $63, %eax
    subq %rdi, %rax
end lz64

begin mix64
    movq %rdi, %rax
    mulq %rsi
    movq $-1, %rdi
    bsrq %rsi, %rsi
    cmovzq %rdi, %rsi
    leaq 63(%rdx), %rax
    subq %rsi, %rax
end mix64

begin words64
    movq %r8, %rax
    testq %rcx, %rcx
    jz .Ldone
    xorq %r9, %r9
    negb %r8b
.Lbody:
    movq (%rsi,%r9,8), %r10
    adcq (%rdx,%r9,8), %r10
    movq %r10, (%rdi,%r9,8)
    incq %r9
    decq %rcx
    jnz .Lbody
    setc %al
.Ldone:
end words64
.section .note.GNU-stack,"",@progbits
