.intel_syntax noprefix

.section .rodata
.p2align 5
.Ledges:
    .quad -1, -1, -1, -1
    .quad  0,  0,  0,  0
    .quad -1, -1, -1, -1
.Lnibbles:
    .fill 32, 1, 15
.Lplus:
    .rept 2
    .byte 4,5,5,6,5,6,6,7,5,6,6,7,6,7,7,8
    .endr
.Lminus:
    .rept 2
    .byte 4,3,3,2,3,2,2,1,3,2,2,1,2,1,1,0
    .endr

.text
# Replace (lo,b,c) by their parity in lo and majority in hi.
.macro csa hi, lo, b, c
    vpxor ymm5, \lo, \b
    vpand \hi, \lo, \b
    vpxor \lo, ymm5, \c
    vpand ymm5, ymm5, \c
    vpor \hi, \hi, ymm5
.endm

.macro pair offset, carry
    vmovdqa ymm6, [rax + \offset]
    vmovdqa ymm7, [rax + \offset + 32]
    csa \carry, ymm0, ymm6, ymm7
.endm

.macro four offset, carry
    pair \offset, ymm8
    pair (\offset+64), ymm9
    csa \carry, ymm1, ymm8, ymm9
.endm

# The difference (4 + popcnt(low)) - (4 - popcnt(high)) is
# nonnegative, so SAD both combines nibbles and sums eight bytes.
.macro countbits v
    vpsrlw ymm5, \v, 4
    vpand \v, \v, ymm13
    vpand ymm5, ymm5, ymm13
    vpshufb \v, ymm14, \v
    vpshufb ymm5, ymm15, ymm5
    vpsadbw \v, \v, ymm5
.endm

.macro fold plane
    countbits \plane
    vpaddq ymm4, ymm4, ymm4
    vpaddq ymm4, ymm4, \plane
.endm

.p2align 5
.globl work
.type work,@function
work:
    test rcx, rcx
    jz .Lreturn
    lea rcx, [rdx + rcx*8]
    vmovdqa ymm13, [rip + .Lnibbles]
    vmovdqa ymm14, [rip + .Lplus]
    vmovdqa ymm15, [rip + .Lminus]
    jmp .Lquery

.p2align 4
.Lsingle:
    # The sum of the two discarded widths is in [0,63].
    mov r11, [rdi + rax*8]
    add r9d, r10d
    shlx r11, r11, r10
    shrx r11, r11, r9
    popcnt r11, r11
.Lstore:
    mov [r8], r11d
    add rdx, 8
    add r8, 4
    cmp rdx, rcx
    je .Ldone
.Lquery:
    mov r9d, [rdx]
    mov r10d, [rdx + 4]
    xor r11d, r11d
    cmp r9d, r10d
    je .Lstore

    # Use the last included bit so an aligned end never reads past x.
    lea esi, [r10 - 1]
    mov eax, r9d
    neg r10d
    shr esi, 6
    shr eax, 6
    cmp eax, esi
    je .Lsingle

    shrx r11, [rdi + rax*8], r9
    mov r9, [rdi + rsi*8]
    shlx r9, r9, r10
    popcnt r11, r11
    popcnt r9, r9
    add r11d, r9d
    lea rax, [rdi + rax*8 + 8]
    lea rsi, [rdi + rsi*8]
    mov r10, rsi
    sub r10, rax
    jz .Lstore
    cmp r10, 128
    jae .Lvector

    # Fewer than sixteen interior words.
    cmp r10d, 32
    jb .Lfew
.Lgroups:
    xor r9d, r9d
    xor esi, esi
    popcnt r9, [rax]
    popcnt rsi, [rax + 8]
    add r11d, r9d
    add r11d, esi
    xor r9d, r9d
    xor esi, esi
    popcnt r9, [rax + 16]
    popcnt rsi, [rax + 24]
    add r11d, r9d
    add r11d, esi
    add rax, 32
    sub r10d, 32
    cmp r10d, 32
    jae .Lgroups
    test r10d, r10d
    jz .Lstore
.Lfew:
    xor r9d, r9d
    popcnt r9, [rax]
    add r11d, r9d
    cmp r10d, 8
    je .Lstore
    xor esi, esi
    popcnt rsi, [rax + 8]
    add r11d, esi
    cmp r10d, 16
    je .Lstore
    xor r9d, r9d
    popcnt r9, [rax + 16]
    add r11d, r9d
    jmp .Lstore

.Ldone:
    vzeroupper
.Lreturn:
    ret

.p2align 5
.Lvector:
    # Peel 1..4 words from each side. Both unaligned loads are
    # completely inside [rax,rsi), even before applying the masks.
    lea r10, [rip + .Ledges]
    mov r9d, eax
    and r9d, 24
    vmovdqu ymm6, [rax]
    vpand ymm6, ymm6, [r10 + r9]
    mov r9d, esi
    neg r9d
    and r9d, 24
    vmovdqu ymm7, [rsi - 32]
    sub r10, r9
    vpand ymm7, ymm7, [r10 + 64]
    add rax, 32
    and rax, -32
    dec rsi
    and rsi, -32
    sub rsi, rax
    sub rsi, 512
    jb .Lmedium

    # Initialize the ones and twos planes with the two peeled vectors.
    vpxor ymm0, ymm6, ymm7
    vpand ymm1, ymm6, ymm7
    vpxor ymm2, ymm2, ymm2
    vpxor ymm3, ymm3, ymm3
    vpxor ymm4, ymm4, ymm4
.p2align 5
.Lblocks:
    four 0, ymm10
    four 128, ymm11
    csa ymm12, ymm2, ymm10, ymm11
    four 256, ymm10
    four 384, ymm11
    csa ymm8, ymm2, ymm10, ymm11
    csa ymm9, ymm3, ymm12, ymm8
    countbits ymm9
    vpaddq ymm4, ymm4, ymm9
    add rax, 512
    sub rsi, 512
    jae .Lblocks

    # Reconstruct the total from the sixteens and four lower planes.
    fold ymm3
    fold ymm2
    fold ymm1
    fold ymm0
    add rsi, 512
    jz .Lsum
.p2align 4
.Lvectors:
    vmovdqa ymm6, [rax]
    countbits ymm6
    vpaddq ymm4, ymm4, ymm6
    add rax, 32
    sub rsi, 32
    jnz .Lvectors
.Lsum:
    vextracti128 xmm5, ymm4, 1
    vpaddq xmm4, xmm4, xmm5
    vpsrldq xmm5, xmm4, 8
    vpaddq xmm4, xmm4, xmm5
    vmovd eax, xmm4
    add r11d, eax
    jmp .Lstore

.Lmedium:
    countbits ymm6
    countbits ymm7
    vpaddq ymm4, ymm6, ymm7
    add rsi, 512
    jmp .Lvectors
.size work,.-work

.section .note.GNU-stack,"",@progbits
