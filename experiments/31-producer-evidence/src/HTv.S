.intel_syntax noprefix
.text
.globl worker
.type worker,@function
worker:
 xor eax,eax
 mov [rdx],eax
 mov r10,rsi
 and esi,1
 shr r10,1
 jz .Ltail
 .p2align 4
.Lloop:
 xor r8d,r8d
 popcnt r8,[rdi]
 xor r9d,r9d
 popcnt r9,[rdi+8]
 add eax,r8d
 mov [rdx+4],eax
 add eax,r9d
 mov [rdx+8],eax
 add rdx,8
 add rdi,16
 dec r10
 jne .Lloop
.Ltail:
 test esi,esi
 jz .Ldone
 popcnt r10,[rdi]
 add eax,r10d
 mov [rdx+4],eax
.Ldone:
 ret
.size worker,.-worker
.section .note.GNU-stack,"",@progbits
