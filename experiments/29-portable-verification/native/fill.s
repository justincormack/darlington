.intel_syntax noprefix
.text
.global __wrap_memset
.type __wrap_memset,@function
__wrap_memset:
    mov r8, rdi
    mov rcx, rdx
    mov eax, esi
    rep stosb
    mov rax, r8
    ret
.size __wrap_memset,.-__wrap_memset
.section .note.GNU-stack,"",@progbits
