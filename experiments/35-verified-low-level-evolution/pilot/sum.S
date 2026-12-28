.text
.globl sum35
.type sum35,@function
sum35:
    mov $255, %eax
    cmpq $3, 0(%rdi)
    ja .Lbad
    cmpq $3, 8(%rdi)
    ja .Lbad
    cmpq $4, 16(%rdi)
    ja .Lbad
    sub $40, %rsp
    mov %rsp, %rsi
    call add35
    call norm35
    cmp %rax, 16(%rdi)
    jb .Lshort
    test %eax,%eax
    je .Ldone
    mov (%rsi), %rcx
    mov %rcx,72(%rdi)
    cmp $1,%eax
    je .Ldone
    mov 8(%rsi), %rcx
    mov %rcx,80(%rdi)
    cmp $2,%eax
    je .Ldone
    mov 16(%rsi), %rcx
    mov %rcx,88(%rdi)
    cmp $3,%eax
    je .Ldone
    mov 24(%rsi), %rcx
    mov %rcx,96(%rdi)
    jmp .Ldone
.Lshort:
    mov $254,%eax
.Ldone:
    add $40,%rsp
.Lbad:
    ret
.size sum35,.-sum35

// Internal ABI: RDI frame and RSI scratch preserved. Only RAX and flags clobbered.
.type add35,@function
add35:
    mov 24(%rdi), %rax
    add 48(%rdi), %rax
    mov %rax,(%rsi)
    mov 32(%rdi), %rax
    adc 56(%rdi), %rax
    mov %rax,8(%rsi)
    mov 40(%rdi), %rax
    adc 64(%rdi), %rax
    mov %rax,16(%rsi)
#ifdef EDITED
    setc %al
    movzbl %al,%eax
#else
    mov $0,%eax
    adc $0,%rax
#endif
    mov %rax,24(%rsi)
    ret
.size add35,.-add35

.type norm35,@function
norm35:
    mov $4,%eax
    cmpq $0,24(%rsi)
    jne .Lreturn
    mov $3,%eax
    cmpq $0,16(%rsi)
    jne .Lreturn
    mov $2,%eax
    cmpq $0,8(%rsi)
    jne .Lreturn
    mov $1,%eax
    cmpq $0,(%rsi)
    jne .Lreturn
    xor %eax,%eax
.Lreturn:
    ret
.size norm35,.-norm35
.section .note.GNU-stack,"",@progbits
