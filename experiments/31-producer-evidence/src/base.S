.intel_syntax noprefix
.text
.globl worker
.type worker,@function
worker:
 xor eax,eax
 cmp rsi,2
 jb .done
 mov rdx,[rdi]
 dec rsi
.loop:
 mov rcx,[rdi+8]
 xor rdx,rcx
 popcnt rdx,rdx
 add rax,rdx
 mov rdx,rcx
 add rdi,8
 dec rsi
 jne .loop
.done:
 ret
.size worker,.-worker
