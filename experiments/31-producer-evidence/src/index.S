.intel_syntax noprefix
.text
.globl worker
.type worker,@function
worker:
 xor eax,eax
 mov [rdx],eax
 test rsi,rsi
 je .done
.loop:
 popcnt rcx,[rdi]
 add eax,ecx
 mov [rdx+4],eax
 add rdi,8
 add rdx,4
 dec rsi
 jne .loop
.done:
 ret
.size worker,.-worker
