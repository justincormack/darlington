
build/supplement/AactiveAlt/aarch64/bench0:     file format elf64-littleaarch64


Disassembly of section .init:

Disassembly of section .plt:

Disassembly of section .text:

0000000000405000 <step>:
  405000:	eb03009f 	cmp	x4, x3
  405004:	aa0003e8 	mov	x8, x0
  405008:	aa1f03e0 	mov	x0, xzr
  40500c:	9a83308a 	csel	x10, x4, x3, cc	// cc = lo, ul, last
  405010:	b400026a 	cbz	x10, 40505c <step+0x5c>
  405014:	aa1f03ee 	mov	x14, xzr
  405018:	aa0103eb 	mov	x11, x1
  40501c:	aa0803ec 	mov	x12, x8
  405020:	aa0a03ed 	mov	x13, x10
  405024:	aa1f03e9 	mov	x9, xzr
  405028:	f840856f 	ldr	x15, [x11], #8
  40502c:	f8408450 	ldr	x16, [x2], #8
  405030:	ab0f000f 	adds	x15, x0, x15
  405034:	9a8e35ce 	cinc	x14, x14, cs	// cs = hs, nlast
  405038:	ab1001ef 	adds	x15, x15, x16
  40503c:	9a8e35c0 	cinc	x0, x14, cs	// cs = hs, nlast
  405040:	f10005ad 	subs	x13, x13, #0x1
  405044:	aa1f03ee 	mov	x14, xzr
  405048:	f800858f 	str	x15, [x12], #8
  40504c:	54fffee1 	b.ne	405028 <step+0x28>  // b.any
  405050:	eb03009f 	cmp	x4, x3
  405054:	540000a3 	b.cc	405068 <step+0x68>  // b.lo, b.ul, b.last
  405058:	1400000f 	b	405094 <step+0x94>
  40505c:	aa1f03e9 	mov	x9, xzr
  405060:	eb03009f 	cmp	x4, x3
  405064:	54000182 	b.cs	405094 <step+0x94>  // b.hs, b.nlast
  405068:	d37df14b 	lsl	x11, x10, #3
  40506c:	cb0a006a 	sub	x10, x3, x10
  405070:	8b0b0108 	add	x8, x8, x11
  405074:	8b0b002b 	add	x11, x1, x11
  405078:	f840856c 	ldr	x12, [x11], #8
  40507c:	ab0c000c 	adds	x12, x0, x12
  405080:	9a893520 	cinc	x0, x9, cs	// cs = hs, nlast
  405084:	f100054a 	subs	x10, x10, #0x1
  405088:	aa1f03e9 	mov	x9, xzr
  40508c:	f800850c 	str	x12, [x8], #8
  405090:	54ffff41 	b.ne	405078 <step+0x78>  // b.any
  405094:	d65f03c0 	ret

Disassembly of section .fini:
