
build/supplement/DactiveAlt/aarch64/bench0:     file format elf64-littleaarch64


Disassembly of section .init:

Disassembly of section .plt:

Disassembly of section .text:

0000000000405000 <step>:
  405000:	ab1f03ff 	cmn	xzr, xzr
  405004:	d1001085 	sub	x5, x4, #0x4
  405008:	b7f802e5 	tbnz	x5, #63, 405064 <step+0x64>
  40500c:	f9400026 	ldr	x6, [x1]
  405010:	f9400047 	ldr	x7, [x2]
  405014:	f9400428 	ldr	x8, [x1, #8]
  405018:	f9400449 	ldr	x9, [x2, #8]
  40501c:	ba0700c6 	adcs	x6, x6, x7
  405020:	ba090108 	adcs	x8, x8, x9
  405024:	f9000006 	str	x6, [x0]
  405028:	f9000408 	str	x8, [x0, #8]
  40502c:	f9400826 	ldr	x6, [x1, #16]
  405030:	f9400847 	ldr	x7, [x2, #16]
  405034:	f9400c28 	ldr	x8, [x1, #24]
  405038:	f9400c49 	ldr	x9, [x2, #24]
  40503c:	ba0700c6 	adcs	x6, x6, x7
  405040:	ba090108 	adcs	x8, x8, x9
  405044:	f9000806 	str	x6, [x0, #16]
  405048:	f9000c08 	str	x8, [x0, #24]
  40504c:	91008000 	add	x0, x0, #0x20
  405050:	91008021 	add	x1, x1, #0x20
  405054:	91008042 	add	x2, x2, #0x20
  405058:	d1001063 	sub	x3, x3, #0x4
  40505c:	aa0503e4 	mov	x4, x5
  405060:	17ffffe9 	b	405004 <step+0x4>
  405064:	b4000104 	cbz	x4, 405084 <step+0x84>
  405068:	f8408426 	ldr	x6, [x1], #8
  40506c:	f8408447 	ldr	x7, [x2], #8
  405070:	ba0700c6 	adcs	x6, x6, x7
  405074:	f8008406 	str	x6, [x0], #8
  405078:	d1000463 	sub	x3, x3, #0x1
  40507c:	d1000484 	sub	x4, x4, #0x1
  405080:	b5ffff44 	cbnz	x4, 405068 <step+0x68>
  405084:	b40000c3 	cbz	x3, 40509c <step+0x9c>
  405088:	f8408426 	ldr	x6, [x1], #8
  40508c:	ba1f00c6 	adcs	x6, x6, xzr
  405090:	f8008406 	str	x6, [x0], #8
  405094:	d1000463 	sub	x3, x3, #0x1
  405098:	b5ffff83 	cbnz	x3, 405088 <step+0x88>
  40509c:	9a1f03e0 	adc	x0, xzr, xzr
  4050a0:	d65f03c0 	ret

Disassembly of section .fini:
