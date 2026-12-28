.text
.globl step
.type step, @function
step:
    push %rbx
    xor %ebx, %ebx
    xor %eax, %eax
    test %rcx, %rcx
    je .Ldone
.Lword:
    xor %r9d, %r9d
    cmp %r8, %rbx
    jae .Lsum
    mov (%rdx,%rbx,8), %r9
.Lsum:
    bt $0, %rax
    adc (%rsi,%rbx,8), %r9
    setc %al
    mov %r9, (%rdi,%rbx,8)
    inc %rbx
    cmp %rcx, %rbx
    jne .Lword
.Ldone:
    pop %rbx
    ret
.size step, .-step
.section .note.GNU-stack,"",@progbits
