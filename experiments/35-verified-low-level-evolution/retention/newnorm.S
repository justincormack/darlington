norm35:
    xor %eax,%eax
    mov 24(%rsi),%rcx
    cmp $1,%rcx
    sbb $-1,%rax
    or 16(%rsi),%rcx
    cmp $1,%rcx
    sbb $-1,%rax
    or 8(%rsi),%rcx
    cmp $1,%rcx
    sbb $-1,%rax
    or (%rsi),%rcx
    cmp $1,%rcx
    sbb $-1,%rax
    ret
