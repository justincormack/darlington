.intel_syntax noprefix
.text
.globl worker
.type worker,@function
worker:
 xor eax,eax
 cmp rsi,2
 jb .Ldone
 dec rsi
 mov r8,rsi
 and esi,3
 shr r8,1
 cmp r8,2
 jb .Ltail
.p2align 5
.Lfour:
 mov rcx,[rdi]
 mov rdx,[rdi+8]
 mov r9,[rdi+16]
 mov r10,[rdi+24]
 xor rcx,rdx
 xor rdx,r9
 xor r9,r10
 xor r10,[rdi+32]
 popcnt rcx,rcx
 popcnt rdx,rdx
 popcnt r9,r9
 popcnt r10,r10
 add rcx,rdx
 add r9,r10
 add rax,rcx
 add rax,r9
 add rdi,32
 sub r8,2
 cmp r8,2
 jae .Lfour
.Ltail:
 test esi,esi
 je .Ldone
.Lone:
 mov rcx,[rdi]
 xor rcx,[rdi+8]
 popcnt rcx,rcx
 add rax,rcx
 add rdi,8
 dec esi
 jne .Lone
.Ldone:
 ret
.size worker,.-worker
.section .note.GNU-stack,"",@progbits
