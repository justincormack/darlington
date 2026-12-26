.intel_syntax noprefix
.text
.globl worker
.type worker,@function
worker:
 xor eax,eax
 cmp rsi,2
 jb .Ldone
 dec rsi
 mov r11,rsi
 and esi,3
 shr r11,1
 cmp r11,2
 jb .Ltail
.p2align 5
.Lfour:
 mov r9,[rdi+8]
 mov rcx,[rdi]
 mov rdx,[rdi+16]
 mov r10,[rdi+24]
 xor rcx,r9
 xor r9,rdx
 xor rdx,r10
 xor r10,[rdi+32]
 popcnt rcx,rcx
 popcnt r9,r9
 popcnt rdx,rdx
 popcnt r10,r10
 add rcx,r9
 add rdx,r10
 add rax,rcx
 add rax,rdx
 add rdi,32
 sub r11,2
 cmp r11,2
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
