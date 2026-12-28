norm35:
    mov 24(%rsi),%rcx
    cmp $1,%rcx
    sbb %eax,%eax
    or 16(%rsi),%rcx
    cmp $1,%rcx
    sbb $-2,%eax
    or 8(%rsi),%rcx
    cmp $1,%rcx
    sbb $-1,%eax
    or (%rsi),%rcx
    cmp $1,%rcx
    sbb $-1,%eax
    ret
