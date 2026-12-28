    .text
    .p2align 4
    .globl seed
    .type seed, @function
seed:
    # rdi = d, rsi = a, rdx = n, rcx = copied, rax = length
    xorl %eax, %eax
    xorl %ecx, %ecx
    testq %rdx, %rdx
    jz .Ldone
    .p2align 4
.Lcopy:
    movq (%rsi,%rcx,8), %r8
    movq %r8, (%rdi,%rcx,8)
    incq %rcx
    testq %r8, %r8
    cmovneq %rcx, %rax
    cmpq %rdx, %rcx
    jb .Lcopy
.Ldone:
    ret
    .size seed, .-seed
    .section .note.GNU-stack,"",@progbits
