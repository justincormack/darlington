
build/x86_64/bench0:     file format elf64-x86-64


Disassembly of section .init:

Disassembly of section .plt:

Disassembly of section .text:

0000000000405000 <step>:
  405000:	45 85 c0             	test   r8d,r8d
  405003:	74 0d                	je     405012 <step+0x12>
  405005:	41 83 f8 01          	cmp    r8d,0x1
  405009:	75 0b                	jne    405016 <step+0x16>
  40500b:	45 31 c9             	xor    r9d,r9d
  40500e:	31 c0                	xor    eax,eax
  405010:	eb 60                	jmp    405072 <step+0x72>
  405012:	31 c0                	xor    eax,eax
  405014:	eb 79                	jmp    40508f <step+0x8f>
  405016:	53                   	push   rbx
  405017:	45 89 c2             	mov    r10d,r8d
  40501a:	41 83 e2 fe          	and    r10d,0xfffffffe
  40501e:	45 31 c9             	xor    r9d,r9d
  405021:	31 c0                	xor    eax,eax
  405023:	66 66 66 66 2e 0f 1f 	data16 data16 data16 cs nop WORD PTR [rax+rax*1+0x0]
  40502a:	84 00 00 00 00 00
  405030:	4e 8b 1c ca          	mov    r11,QWORD PTR [rdx+r9*8]
  405034:	4e 03 1c ce          	add    r11,QWORD PTR [rsi+r9*8]
  405038:	0f 92 c3             	setb   bl
  40503b:	0f b6 c0             	movzx  eax,al
  40503e:	4c 01 d8             	add    rax,r11
  405041:	41 0f 92 c3          	setb   r11b
  405045:	41 08 db             	or     r11b,bl
  405048:	4a 89 04 cf          	mov    QWORD PTR [rdi+r9*8],rax
  40504c:	4a 8b 5c ca 08       	mov    rbx,QWORD PTR [rdx+r9*8+0x8]
  405051:	41 80 c3 ff          	add    r11b,0xff
  405055:	4a 13 5c ce 08       	adc    rbx,QWORD PTR [rsi+r9*8+0x8]
  40505a:	0f 92 c0             	setb   al
  40505d:	4a 89 5c cf 08       	mov    QWORD PTR [rdi+r9*8+0x8],rbx
  405062:	49 83 c1 02          	add    r9,0x2
  405066:	4d 39 ca             	cmp    r10,r9
  405069:	75 c5                	jne    405030 <step+0x30>
  40506b:	41 f6 c0 01          	test   r8b,0x1
  40506f:	5b                   	pop    rbx
  405070:	74 1d                	je     40508f <step+0x8f>
  405072:	4a 8b 14 ca          	mov    rdx,QWORD PTR [rdx+r9*8]
  405076:	4a 03 14 ce          	add    rdx,QWORD PTR [rsi+r9*8]
  40507a:	41 0f 92 c2          	setb   r10b
  40507e:	44 0f b6 d8          	movzx  r11d,al
  405082:	49 01 d3             	add    r11,rdx
  405085:	0f 92 c0             	setb   al
  405088:	44 08 d0             	or     al,r10b
  40508b:	4e 89 1c cf          	mov    QWORD PTR [rdi+r9*8],r11
  40508f:	41 39 c8             	cmp    r8d,ecx
  405092:	73 51                	jae    4050e5 <step+0xe5>
  405094:	44 89 c2             	mov    edx,r8d
  405097:	41 89 c9             	mov    r9d,ecx
  40509a:	44 29 c1             	sub    ecx,r8d
  40509d:	4c 8d 42 01          	lea    r8,[rdx+0x1]
  4050a1:	f6 c1 01             	test   cl,0x1
  4050a4:	74 11                	je     4050b7 <step+0xb7>
  4050a6:	0f b6 c8             	movzx  ecx,al
  4050a9:	48 03 0c d6          	add    rcx,QWORD PTR [rsi+rdx*8]
  4050ad:	0f 92 c0             	setb   al
  4050b0:	48 89 0c d7          	mov    QWORD PTR [rdi+rdx*8],rcx
  4050b4:	4c 89 c2             	mov    rdx,r8
  4050b7:	4d 39 c1             	cmp    r9,r8
  4050ba:	74 29                	je     4050e5 <step+0xe5>
  4050bc:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
  4050c0:	0f b6 c0             	movzx  eax,al
  4050c3:	48 03 04 d6          	add    rax,QWORD PTR [rsi+rdx*8]
  4050c7:	48 89 04 d7          	mov    QWORD PTR [rdi+rdx*8],rax
  4050cb:	48 8b 4c d6 08       	mov    rcx,QWORD PTR [rsi+rdx*8+0x8]
  4050d0:	48 83 d1 00          	adc    rcx,0x0
  4050d4:	0f 92 c0             	setb   al
  4050d7:	48 89 4c d7 08       	mov    QWORD PTR [rdi+rdx*8+0x8],rcx
  4050dc:	48 83 c2 02          	add    rdx,0x2
  4050e0:	49 39 d1             	cmp    r9,rdx
  4050e3:	75 db                	jne    4050c0 <step+0xc0>
  4050e5:	0f b6 c0             	movzx  eax,al
  4050e8:	c3                   	ret

Disassembly of section .fini:
