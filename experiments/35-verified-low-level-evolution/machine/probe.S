.section .probe,"ax",@progbits
.global caller35, add35
.type caller35,@function
caller35:
    pushq %rbx
    call add35
    popq %rbx
    ret
.size caller35,.-caller35

.type add35,@function
add35:
    movq %rdi, %rax
    xorl %edx, %edx
    addq %rsi, %rax
    adcq $0, %rdx
    ret
.size add35,.-add35
.section .note.GNU-stack,"",@progbits
