
build/x86_64/bench0:     file format elf64-x86-64


Disassembly of section .init:

Disassembly of section .plt:

Disassembly of section .text:

0000000000405000 <step>:
  405000:	53                   	push   %rbx
  405001:	31 db                	xor    %ebx,%ebx
  405003:	31 c0                	xor    %eax,%eax
  405005:	48 85 c9             	test   %rcx,%rcx
  405008:	74 24                	je     40502e <step+0x2e>
  40500a:	45 31 c9             	xor    %r9d,%r9d
  40500d:	4c 39 c3             	cmp    %r8,%rbx
  405010:	73 04                	jae    405016 <step+0x16>
  405012:	4c 8b 0c da          	mov    (%rdx,%rbx,8),%r9
  405016:	48 0f ba e0 00       	bt     $0x0,%rax
  40501b:	4c 13 0c de          	adc    (%rsi,%rbx,8),%r9
  40501f:	0f 92 c0             	setb   %al
  405022:	4c 89 0c df          	mov    %r9,(%rdi,%rbx,8)
  405026:	48 ff c3             	inc    %rbx
  405029:	48 39 cb             	cmp    %rcx,%rbx
  40502c:	75 dc                	jne    40500a <step+0xa>
  40502e:	5b                   	pop    %rbx
  40502f:	c3                   	ret

Disassembly of section .fini:
