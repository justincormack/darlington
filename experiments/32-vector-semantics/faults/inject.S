.text
.globl launch
.type launch,@function
launch:
    mov %rsi,%r11
    lea 128(%rdi),%rsi
    mov $16,%r8d
    mov $16,%ecx
    xor %edx,%edx
    xor %eax,%eax
    vpbroadcastq (%rdi),%ymm0
    vpxor %ymm1,%ymm1,%ymm1
    vpbroadcastd mask(%rip),%ymm2
    vbroadcasti128 table(%rip),%ymm3
    vmovdqu acc(%rip),%ymm4
    vpxor %ymm5,%ymm5,%ymm5
    vpxor %ymm6,%ymm6,%ymm6
    vpxor %ymm7,%ymm7,%ymm7
    jmp *%r11
.size launch,.-launch
.section .note.GNU-stack,"",@progbits
