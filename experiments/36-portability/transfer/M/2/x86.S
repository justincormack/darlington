.text
.globl step
.type step,@function
step:
    xor %r9d,%r9d
    xor %eax,%eax
    test %r8,%r8
    jz .Lsuffix
.Lboth:
    mov (%rdx,%r9,8),%r10
    adc (%rsi,%r9,8),%r10
    mov %r10,(%rdi,%r9,8)
    inc %r9
    dec %rcx
    dec %r8
    jnz .Lboth
.Lsuffix:
    jrcxz .Ldone
.Lone:
    mov (%rsi,%r9,8),%r10
    adc $0,%r10
    mov %r10,(%rdi,%r9,8)
    inc %r9
    dec %rcx
    jnz .Lone
.Ldone:
    setc %al
    ret
.size step,.-step
.section .note.GNU-stack,"",@progbits
