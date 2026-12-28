.text
.globl invoke35
.type invoke35,@function
invoke35:
    push %rbx
    push %rbp
    push %r12
    push %r13
    push %r14
    push %r15
    sub $8,%rsp
    mov %rsp,(%rsp)
    mov $11,%ebx
    mov $22,%ebp
    mov $33,%r12d
    mov $44,%r13d
    mov $55,%r14d
    mov $66,%r15d
    call sum35
    cmp %rsp,(%rsp)
    jne fail
    cmp $11,%rbx
    jne fail
    cmp $22,%rbp
    jne fail
    cmp $33,%r12
    jne fail
    cmp $44,%r13
    jne fail
    cmp $55,%r14
    jne fail
    cmp $66,%r15
    jne fail
    pushfq
    pop %rcx
    test $1024,%rcx
    jne fail
    add $8,%rsp
    pop %r15
    pop %r14
    pop %r13
    pop %r12
    pop %rbp
    pop %rbx
    ret
fail:
    ud2
.size invoke35,.-invoke35
.section .note.GNU-stack,"",@progbits
