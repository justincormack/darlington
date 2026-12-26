.intel_syntax noprefix
.text
.globl worker
.type worker,@function
worker:
    xor eax,eax
    cmp rsi,2
    jb .Ldone
    mov rdx,[rdi]
    dec rsi
    mov r8,rsi
    and esi,1
    shr r8,1
    jz .Ltail
.p2align 4
.Lpairs:
    mov rcx,[rdi+8]
    mov r9,[rdi+16]
    xor rdx,rcx
    xor rcx,r9
    popcnt rdx,rdx
    popcnt rcx,rcx
    add rdi,16
    add rax,rdx
    mov rdx,r9
    add rax,rcx
    dec r8
    jnz .Lpairs
.Ltail:
    test esi,esi
    jz .Ldone
    xor rdx,[rdi+8]
    popcnt rdx,rdx
    add rax,rdx
.Ldone:
    ret
.size worker,.-worker
.section .note.GNU-stack,"",@progbits
