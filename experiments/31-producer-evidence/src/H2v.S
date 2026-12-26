.intel_syntax noprefix
.text
.globl worker
.type worker,@function
worker:
    xor eax,eax
    cmp rsi,2
    jb .Ldone
    mov r11,[rdi]
    dec rsi
    mov r10,rsi
    and esi,1
    shr r10,1
    jz .Ltail
.p2align 4
.Lpairs:
    mov r9,[rdi+16]
    mov rcx,[rdi+8]
    xor r11,rcx
    xor rcx,r9
    popcnt r11,r11
    popcnt rcx,rcx
    add rdi,16
    add rax,r11
    mov r11,r9
    add rax,rcx
    dec r10
    jnz .Lpairs
.Ltail:
    test esi,esi
    jz .Ldone
    xor r11,[rdi+8]
    popcnt r11,r11
    add rax,r11
.Ldone:
    ret
.size worker,.-worker
.section .note.GNU-stack,"",@progbits
