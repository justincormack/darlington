.intel_syntax noprefix
.text
.globl worker
.type worker,@function
worker:
 xor eax,eax
 cmp rsi,2
 jb .exit
 dec rsi
 mov r8,rsi
 and rsi,1
 shr r8,1
 je .tail
.body:
 mov rcx,[rdi]
 mov rdx,[rdi+8]
 xor rcx,rdx
 xor rdx,[rdi+16]
 popcnt rcx,rcx
 popcnt rdx,rdx
 add rax,rcx
 add rax,rdx
 add rdi,16
 dec r8
 jne .body
.tail:
 test rsi,rsi
 je .exit
 mov rcx,[rdi]
 xor rcx,[rdi+8]
 popcnt rcx,rcx
 add rax,rcx
.exit:
 ret
.size worker,.-worker
