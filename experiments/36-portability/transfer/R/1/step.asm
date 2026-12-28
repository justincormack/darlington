
build/x86_64/bench0:     file format elf64-x86-64


Disassembly of section .init:

Disassembly of section .plt:

Disassembly of section .text:

0000000000405000 <step>:
  405000:	53                   	push   rbx
  405001:	b8 01 00 00 00       	mov    eax,0x1
  405006:	49 83 f8 02          	cmp    r8,0x2
  40500a:	0f 82 7e 00 00 00    	jb     40508e <step+0x8e>
  405010:	45 31 d2             	xor    r10d,r10d
  405013:	45 31 c9             	xor    r9d,r9d
  405016:	66 2e 0f 1f 84 00 00 	cs nop WORD PTR [rax+rax*1+0x0]
  40501d:	00 00 00
  405020:	4e 8b 1c d2          	mov    r11,QWORD PTR [rdx+r10*8]
  405024:	4e 03 1c d6          	add    r11,QWORD PTR [rsi+r10*8]
  405028:	0f 92 c3             	setb   bl
  40502b:	45 0f b6 c9          	movzx  r9d,r9b
  40502f:	4d 01 d9             	add    r9,r11
  405032:	41 0f 92 c3          	setb   r11b
  405036:	41 08 db             	or     r11b,bl
  405039:	4e 89 0c d7          	mov    QWORD PTR [rdi+r10*8],r9
  40503d:	48 8b 1c c2          	mov    rbx,QWORD PTR [rdx+rax*8]
  405041:	41 80 c3 ff          	add    r11b,0xff
  405045:	48 13 1c c6          	adc    rbx,QWORD PTR [rsi+rax*8]
  405049:	41 0f 92 c1          	setb   r9b
  40504d:	48 89 1c c7          	mov    QWORD PTR [rdi+rax*8],rbx
  405051:	41 83 c2 02          	add    r10d,0x2
  405055:	41 81 e2 ff 1f 00 00 	and    r10d,0x1fff
  40505c:	49 8d 42 01          	lea    rax,[r10+0x1]
  405060:	4c 39 c0             	cmp    rax,r8
  405063:	72 bb                	jb     405020 <step+0x20>
  405065:	4d 39 c2             	cmp    r10,r8
  405068:	73 2f                	jae    405099 <step+0x99>
  40506a:	41 c1 e2 03          	shl    r10d,0x3
  40506e:	4a 8b 14 12          	mov    rdx,QWORD PTR [rdx+r10*1]
  405072:	4a 03 14 16          	add    rdx,QWORD PTR [rsi+r10*1]
  405076:	41 0f 92 c0          	setb   r8b
  40507a:	45 0f b6 d9          	movzx  r11d,r9b
  40507e:	49 01 d3             	add    r11,rdx
  405081:	41 0f 92 c1          	setb   r9b
  405085:	45 08 c1             	or     r9b,r8b
  405088:	4e 89 1c 17          	mov    QWORD PTR [rdi+r10*1],r11
  40508c:	eb 2c                	jmp    4050ba <step+0xba>
  40508e:	45 31 c9             	xor    r9d,r9d
  405091:	45 31 d2             	xor    r10d,r10d
  405094:	4d 39 c2             	cmp    r10,r8
  405097:	72 d1                	jb     40506a <step+0x6a>
  405099:	4c 89 d0             	mov    rax,r10
  40509c:	eb 1c                	jmp    4050ba <step+0xba>
  40509e:	66 90                	xchg   ax,ax
  4050a0:	41 0f b6 d1          	movzx  edx,r9b
  4050a4:	83 e2 01             	and    edx,0x1
  4050a7:	48 03 14 c6          	add    rdx,QWORD PTR [rsi+rax*8]
  4050ab:	41 0f 92 c1          	setb   r9b
  4050af:	48 89 14 c7          	mov    QWORD PTR [rdi+rax*8],rdx
  4050b3:	ff c0                	inc    eax
  4050b5:	25 ff 1f 00 00       	and    eax,0x1fff
  4050ba:	48 39 c8             	cmp    rax,rcx
  4050bd:	72 e1                	jb     4050a0 <step+0xa0>
  4050bf:	41 0f b6 c1          	movzx  eax,r9b
  4050c3:	5b                   	pop    rbx
  4050c4:	c3                   	ret

Disassembly of section .fini:
