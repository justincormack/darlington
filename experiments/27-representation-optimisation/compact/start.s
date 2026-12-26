.intel_syntax noprefix
.text
.globl work
.type work,@function
work:
    mov rcx, rdx
    xor eax, eax
    xor edx, edx
    test rsi, rsi
    je .Ldone
    xor r8d, r8d
.Lword:
    mov r9, [rdi+r8*8]
    test r9b, 1
    je .Lnext
    mov [rcx+rax*8], r9
    add rdx, r9
    inc rax
.Lnext:
    inc r8
    cmp r8, rsi
    jb .Lword
.Ldone:
    ret
.size work,.-work
.section .note.GNU-stack,"",@progbits
