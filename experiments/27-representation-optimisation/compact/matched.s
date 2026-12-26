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
    cmp rsi,4
    jb .Lword
.Lgroup:
    mov r9,[rdi+r8*8+0]
    test r9b,1
    jz .Lskip0
    mov [rcx+rax*8],r9
    add rdx,r9
    inc rax
.Lskip0:
    mov r9,[rdi+r8*8+8]
    test r9b,1
    jz .Lskip1
    mov [rcx+rax*8],r9
    add rdx,r9
    inc rax
.Lskip1:
    mov r9,[rdi+r8*8+16]
    test r9b,1
    jz .Lskip2
    mov [rcx+rax*8],r9
    add rdx,r9
    inc rax
.Lskip2:
    mov r9,[rdi+r8*8+24]
    test r9b,1
    jz .Lskip3
    mov [rcx+rax*8],r9
    add rdx,r9
    inc rax
.Lskip3:
    add r8,4
    mov r10,rsi
    sub r10,r8
    cmp r10,4
    jae .Lgroup
    test r10,r10
    je .Ldone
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
