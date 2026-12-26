.intel_syntax noprefix
.text
.global abi
.type abi,@function
abi:
    push rbx
    push rbp
    push r12
    push r13
    push r14
    push r15
    sub rsp,8
    mov rbx,1111
    mov rbp,2222
    mov r12,3333
    mov r13,4444
    mov r14,5555
    mov r15,6666
    call work
    cmp rbx,1111
    jne .Lbad
    cmp rbp,2222
    jne .Lbad
    cmp r12,3333
    jne .Lbad
    cmp r13,4444
    jne .Lbad
    cmp r14,5555
    jne .Lbad
    cmp r15,6666
    jne .Lbad
    add rsp,8
    pop r15
    pop r14
    pop r13
    pop r12
    pop rbp
    pop rbx
    ret
.Lbad:
    ud2
.size abi,.-abi
.section .note.GNU-stack,"",@progbits
