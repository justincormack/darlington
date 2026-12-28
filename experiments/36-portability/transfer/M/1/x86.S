.text
.globl step
.type step,@function
step:
    xor %eax,%eax
    xor %r9d,%r9d
    test %r8,%r8
    je .Lcheck
.Lboth:
    mov (%rdx,%r9,8),%r10
    adc (%rsi,%r9,8),%r10
    mov %r10,(%rdi,%r9,8)
    inc %r9
    dec %rcx
    dec %r8
    jne .Lboth
.Lcheck:
    jrcxz .Ldone
.Ltail:
    mov (%rsi,%r9,8),%r10
    adc %rax,%r10
    mov %r10,(%rdi,%r9,8)
    inc %r9
    dec %rcx
    jne .Ltail
.Ldone:
    setc %al
    ret
.size step,.-step
.section .note.GNU-stack,"",@progbits
