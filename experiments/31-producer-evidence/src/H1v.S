.intel_syntax noprefix
.text
.p2align 4
.globl worker
.type worker,@function
worker:
 xor eax,eax
 cmp rsi,2
 jb .Ldone
 dec rsi
 xor ecx,ecx
 mov rdx,rsi
 and rdx,-4
 jz .Ltail
.p2align 4
.Lbody:
 mov r9,[rdi+rcx*8+8]
 mov r8,[rdi+rcx*8]
 mov r10,[rdi+rcx*8+16]
 mov r11,[rdi+rcx*8+24]
 xor r8,[rdi+rcx*8+8]
 xor r9,[rdi+rcx*8+16]
 xor r10,[rdi+rcx*8+24]
 xor r11,[rdi+rcx*8+32]
 popcnt r8,r8
 popcnt r9,r9
 popcnt r10,r10
 popcnt r11,r11
 add eax,r8d
 add eax,r9d
 add eax,r10d
 add eax,r11d
 add rcx,4
 cmp rcx,rdx
 jb .Lbody
.Ltail:
 cmp rcx,rsi
 je .Ldone
.Lsingle:
 mov r8,[rdi+rcx*8]
 xor r8,[rdi+rcx*8+8]
 popcnt r8,r8
 add eax,r8d
 inc rcx
 cmp rcx,rsi
 jb .Lsingle
.Ldone:
 ret
.size worker,.-worker
.section .note.GNU-stack,"",@progbits
