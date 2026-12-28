.text
.globl step
.type step,@function
step:
    xor %eax,%eax
    xor %r9d,%r9d
    test %r8,%r8
    jz .Lcheck
.Lboth:
    mov (%rsi,%r9,8),%r10
    adc (%rdx,%r9,8),%r10
    mov %r10,(%rdi,%r9,8)
    inc %r9
    dec %rcx
    dec %r8
    jnz .Lboth
.Lcheck:
    jrcxz .Ldone
.Ltail:
    mov (%rsi,%r9,8),%r10
    adc %rax,%r10
    mov %r10,(%rdi,%r9,8)
    inc %r9
    dec %rcx
    jnz .Ltail
.Ldone:
    adc %rax,%rax
    ret
.size step,.-step
.section .note.GNU-stack,"",@progbits
