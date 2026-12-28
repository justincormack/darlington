
build/0/bench32:     file format elf64-x86-64


Disassembly of section .init:

Disassembly of section .plt:

Disassembly of section .text:

0000000000402020 <poly>:
  402020:	48 8b 47 10          	mov    0x10(%rdi),%rax
  402024:	4c 8b 07             	mov    (%rdi),%r8
  402027:	4c 8b 4f 08          	mov    0x8(%rdi),%r9
  40202b:	49 89 c2             	mov    %rax,%r10
  40202e:	4d 0f af d1          	imul   %r9,%r10
  402032:	49 f7 e0             	mul    %r8
  402035:	48 89 c1             	mov    %rax,%rcx
  402038:	48 89 d6             	mov    %rdx,%rsi
  40203b:	4c 01 d6             	add    %r10,%rsi
  40203e:	48 8b 47 18          	mov    0x18(%rdi),%rax
  402042:	49 0f af c0          	imul   %r8,%rax
  402046:	48 01 c6             	add    %rax,%rsi
  402049:	48 03 4f 20          	add    0x20(%rdi),%rcx
  40204d:	48 13 77 28          	adc    0x28(%rdi),%rsi
  402051:	48 89 c8             	mov    %rcx,%rax
  402054:	49 f7 e0             	mul    %r8
  402057:	4c 0f af c9          	imul   %rcx,%r9
  40205b:	4c 01 ca             	add    %r9,%rdx
  40205e:	49 0f af f0          	imul   %r8,%rsi
  402062:	48 01 f2             	add    %rsi,%rdx
  402065:	48 03 47 30          	add    0x30(%rdi),%rax
  402069:	48 13 57 38          	adc    0x38(%rdi),%rdx
  40206d:	c3                   	ret

Disassembly of section .fini:
