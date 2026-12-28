.text
.globl step
.type step,@function
step:
    xor %r9d,%r9d
    xor %eax,%eax
.Ltest:
    cmp %rcx,%r9
    je .Ldone
    xor %r10d,%r10d
    cmp %r8,%r9
    jae .Ltail
    mov (%rdx,%r9,8),%r10
.Ltail:
    bt $0,%rax
    adc (%rsi,%r9,8),%r10
    setc %al
    mov %r10,(%rdi,%r9,8)
    inc %r9
    jmp .Ltest
.Ldone:
    ret
.size step,.-step
.section .note.GNU-stack,"",@progbits
