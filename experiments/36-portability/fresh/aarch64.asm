
build/aarch64/bench0:     file format elf64-littleaarch64


Disassembly of section .init:

Disassembly of section .plt:

Disassembly of section .text:

0000000000404600 <step>:
  404600:	aa1f03e6 	mov	x6, xzr
  404604:	ab1f03ff 	cmn	xzr, xzr
  404608:	aa0403e5 	mov	x5, x4
  40460c:	b40000e5 	cbz	x5, 404628 <step+0x28>
  404610:	f8408427 	ldr	x7, [x1], #8
  404614:	f8408448 	ldr	x8, [x2], #8
  404618:	ba0800e7 	adcs	x7, x7, x8
  40461c:	f8008407 	str	x7, [x0], #8
  404620:	d10004a5 	sub	x5, x5, #0x1
  404624:	b5ffff65 	cbnz	x5, 404610 <step+0x10>
  404628:	cb040063 	sub	x3, x3, x4
  40462c:	b40000c3 	cbz	x3, 404644 <step+0x44>
  404630:	f8408427 	ldr	x7, [x1], #8
  404634:	ba1f00e7 	adcs	x7, x7, xzr
  404638:	f8008407 	str	x7, [x0], #8
  40463c:	d1000463 	sub	x3, x3, #0x1
  404640:	b5ffff83 	cbnz	x3, 404630 <step+0x30>
  404644:	9a8634c0 	cinc	x0, x6, cs	// cs = hs, nlast
  404648:	d65f03c0 	ret

Disassembly of section .fini:
