.intel_syntax noprefix
.text
.globl work
.type work,@function
work:
    test rcx,rcx
    je .Ldone
.Lquery:
    mov eax,[rdx]
    mov r10d,[rdx+4]
    mov esi,eax
    mov r11d,r10d
    shr esi,6
    shr r11d,6
    xor r9d,r9d
    and eax,63
    jz .Lupper
    bzhi rax,[rdi+rsi*8],rax
    popcnt r9,rax
    neg r9d
.Lupper:
    and r10d,63
    jz .Lscan
    bzhi rax,[rdi+r11*8],r10
    popcnt rax,rax
    add r9d,eax
.Lscan:
    cmp esi,r11d
    jae .Lemit
.Lloop:
    popcnt rax,[rdi+rsi*8]
    add r9d,eax
    inc esi
    cmp esi,r11d
    jb .Lloop
.Lemit:
    mov [r8],r9d
    add rdx,8
    add r8,4
    dec rcx
    jne .Lquery
.Ldone:
    ret
.size work,.-work
.section .note.GNU-stack,"",@progbits
