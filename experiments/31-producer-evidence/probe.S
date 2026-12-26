// SysV probe(void *fn, const uint64_t *x, size_t n, uint32_t *y,
//             void *stack_top, uint64_t *result). Single-threaded.
// Return 0 when the callee restored the stack and nonvolatile state.
.text
.globl probe
.type probe,@function
probe:
    push %rbx
    push %rbp
    push %r12
    push %r13
    push %r14
    push %r15
    mov %rsp, saved(%rip)
    mov %r8, top(%rip)
    mov %r9, dest(%rip)
    stmxcsr csr(%rip)
    fnstcw ctrl(%rip)
    mov %rdi, %r11
    mov %rsi, %rdi
    mov %rdx, %rsi
    mov %rcx, %rdx
    movabs $0x452315679ba0defc, %rbx
    movabs $0x663315679ba0defc, %rbp
    movabs $0x773315679ba0defc, %r12
    movabs $0x883315679ba0defc, %r13
    movabs $0x993315679ba0defc, %r14
    movabs $0xaa3315679ba0defc, %r15
    mov %r8, %rsp
    call *%r11
    mov dest(%rip), %r10
    mov %rax,(%r10)
    mov %rsp,%rcx
    mov saved(%rip),%rsp
    pushfq
    pop %rdx
    cld
    stmxcsr csr2(%rip)
    fnstcw ctrl2(%rip)
    ldmxcsr csr(%rip)
    fldcw ctrl(%rip)
    mov $1,%eax
    test $1024,%edx
    jne .Lbad
    cmp top(%rip),%rcx
    jne .Lbad
    mov csr(%rip),%ecx
    xor csr2(%rip),%ecx
    test $0xffc0,%ecx
    jne .Lbad
    mov ctrl(%rip),%cx
    cmp ctrl2(%rip),%cx
    jne .Lbad
    movabs $0x452315679ba0defc, %r10
    cmp %r10,%rbx
    jne .Lbad
    movabs $0x663315679ba0defc, %r10
    cmp %r10,%rbp
    jne .Lbad
    movabs $0x773315679ba0defc, %r10
    cmp %r10,%r12
    jne .Lbad
    movabs $0x883315679ba0defc, %r10
    cmp %r10,%r13
    jne .Lbad
    movabs $0x993315679ba0defc, %r10
    cmp %r10,%r14
    jne .Lbad
    movabs $0xaa3315679ba0defc, %r10
    cmp %r10,%r15
    jne .Lbad
    xor %eax,%eax
.Lbad:
    pop %r15
    pop %r14
    pop %r13
    pop %r12
    pop %rbp
    pop %rbx
    ret
.size probe,.-probe
.bss
.balign 8
saved: .zero 8
top: .zero 8
dest: .zero 8
csr: .zero 4
csr2: .zero 4
ctrl: .zero 2
ctrl2: .zero 2
.section .note.GNU-stack,"",@progbits
