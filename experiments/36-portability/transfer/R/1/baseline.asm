
build/x86_64/bench0:     file format elf64-x86-64


Disassembly of section .init:

Disassembly of section .plt:

Disassembly of section .text:

0000000000405000 <step>:
  405000:	31 c0                	xor    eax,eax
  405002:	48 85 c9             	test   rcx,rcx
  405005:	74 35                	je     40503c <step+0x3c>
  405007:	45 31 c9             	xor    r9d,r9d
  40500a:	eb 23                	jmp    40502f <step+0x2f>
  40500c:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
  405010:	4e 8b 14 ca          	mov    r10,QWORD PTR [rdx+r9*8]
  405014:	0f b6 c0             	movzx  eax,al
  405017:	0f ba e0 00          	bt     eax,0x0
  40501b:	4e 13 14 ce          	adc    r10,QWORD PTR [rsi+r9*8]
  40501f:	4e 89 14 cf          	mov    QWORD PTR [rdi+r9*8],r10
  405023:	4d 8d 49 01          	lea    r9,[r9+0x1]
  405027:	0f 92 c0             	setb   al
  40502a:	4c 39 c9             	cmp    rcx,r9
  40502d:	74 0a                	je     405039 <step+0x39>
  40502f:	4d 39 c1             	cmp    r9,r8
  405032:	72 dc                	jb     405010 <step+0x10>
  405034:	45 31 d2             	xor    r10d,r10d
  405037:	eb db                	jmp    405014 <step+0x14>
  405039:	0f b6 c0             	movzx  eax,al
  40503c:	c3                   	ret

Disassembly of section .fini:
