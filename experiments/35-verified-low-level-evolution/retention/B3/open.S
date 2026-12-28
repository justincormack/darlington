norm35:
    cmpq $0,24(%rsi)
    jne .LnormFour
    cmpq $0,16(%rsi)
    jne .LnormThree
    cmpq $0,8(%rsi)
    jne .LnormTwo
    xor %eax,%eax
    cmpq $0,(%rsi)
    setne %al
    ret
.LnormFour:
    mov $4,%eax
    ret
.LnormThree:
    mov $3,%eax
    ret
.LnormTwo:
    mov $2,%eax
    ret
