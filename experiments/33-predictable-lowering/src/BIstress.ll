target triple = "x86_64-unknown-linux-gnu"

@nibbles = private unnamed_addr constant <32 x i8> <
  i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3,
  i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4,
  i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3,
  i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4
>, align 32

declare <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8>, <32 x i8>)
declare <4 x i64> @llvm.x86.avx2.psad.bw(<32 x i8>, <32 x i8>)
declare i64 @llvm.vector.reduce.add.v4i64(<4 x i64>)
declare i64 @llvm.ctpop.i64(i64)

define void @work(ptr noalias readonly %x, i64 %n, ptr noalias readonly %q,
                  i64 %m, ptr noalias writeonly %out, ptr %scratch) nounwind {
entry:
  %none = icmp eq i64 %m, 0
  br i1 %none, label %done, label %setup

setup:
  %table = load <32 x i8>, ptr @nibbles, align 32
  br label %query

query:
  %j = phi i64 [ 0, %setup ], [ %next.j, %emit ]
  %pair = shl i64 %j, 1
  %lp = getelementptr i32, ptr %q, i64 %pair
  %hp = getelementptr i32, ptr %lp, i64 1
  %lo32 = load i32, ptr %lp, align 4
  %hi32 = load i32, ptr %hp, align 4
  %lo = zext i32 %lo32 to i64
  %hi = zext i32 %hi32 to i64
  %first = lshr i64 %lo, 6
  %end = lshr i64 %hi, 6
  %span = sub i64 %end, %first
  %whole = and i64 %span, -4
  %limit = add i64 %first, %whole
  %has.vec = icmp ne i64 %whole, 0
  br i1 %has.vec, label %vector.setup, label %tail.test

vector.setup:
  %paired = and i64 %whole, -8
  %pair.limit = add i64 %first, %paired
  %has.pair = icmp ne i64 %paired, 0
  br i1 %has.pair, label %vector, label %single.test

vector:
  %i = phi i64 [ %first, %vector.setup ], [ %next.i, %vector ]
  %sums.a = phi <4 x i64> [ zeroinitializer, %vector.setup ], [ %updated.a, %vector ]
  %sums.b = phi <4 x i64> [ zeroinitializer, %vector.setup ], [ %updated.b, %vector ]
  %vp.a = getelementptr i64, ptr %x, i64 %i
  %bytes.a = load <32 x i8>, ptr %vp.a, align 8
  %low.a = and <32 x i8> %bytes.a, splat (i8 15)
  %pairs.a = bitcast <32 x i8> %bytes.a to <16 x i16>
  %shifted.a = lshr <16 x i16> %pairs.a, splat (i16 4)
  %shift.bytes.a = bitcast <16 x i16> %shifted.a to <32 x i8>
  %high.a = and <32 x i8> %shift.bytes.a, splat (i8 15)
  %lc.a = call <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8> %table, <32 x i8> %low.a)
  %hc.a = call <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8> %table, <32 x i8> %high.a)
  %counts.a = add <32 x i8> %lc.a, %hc.a
  %words.a = call <4 x i64> @llvm.x86.avx2.psad.bw(<32 x i8> %counts.a, <32 x i8> zeroinitializer)
  %updated.a = add <4 x i64> %sums.a, %words.a

  %second = add i64 %i, 4
  %vp.b = getelementptr i64, ptr %x, i64 %second
  %bytes.b = load <32 x i8>, ptr %vp.b, align 8
  %low.b = and <32 x i8> %bytes.b, splat (i8 15)
  %pairs.b = bitcast <32 x i8> %bytes.b to <16 x i16>
  %shifted.b = lshr <16 x i16> %pairs.b, splat (i16 4)
  %shift.bytes.b = bitcast <16 x i16> %shifted.b to <32 x i8>
  %high.b = and <32 x i8> %shift.bytes.b, splat (i8 15)
  %lc.b = call <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8> %table, <32 x i8> %low.b)
  %hc.b = call <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8> %table, <32 x i8> %high.b)
  %counts.b = add <32 x i8> %lc.b, %hc.b
  %words.b = call <4 x i64> @llvm.x86.avx2.psad.bw(<32 x i8> %counts.b, <32 x i8> zeroinitializer)
  %updated.b = add <4 x i64> %sums.b, %words.b
  %next.i = add i64 %i, 8
  %more.vec = icmp ult i64 %next.i, %pair.limit
  br i1 %more.vec, label %vector, label %single.test

single.test:
  %a = phi <4 x i64> [ zeroinitializer, %vector.setup ], [ %updated.a, %vector ]
  %b = phi <4 x i64> [ zeroinitializer, %vector.setup ], [ %updated.b, %vector ]
  %has.single = icmp ult i64 %pair.limit, %limit
  br i1 %has.single, label %single, label %reduce

single:
  %vp.single = getelementptr i64, ptr %x, i64 %pair.limit
  %bytes.single = load <32 x i8>, ptr %vp.single, align 8
  %low.single = and <32 x i8> %bytes.single, splat (i8 15)
  %pairs.single = bitcast <32 x i8> %bytes.single to <16 x i16>
  %shifted.single = lshr <16 x i16> %pairs.single, splat (i16 4)
  %shift.bytes.single = bitcast <16 x i16> %shifted.single to <32 x i8>
  %high.single = and <32 x i8> %shift.bytes.single, splat (i8 15)
  %lc.single = call <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8> %table, <32 x i8> %low.single)
  %hc.single = call <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8> %table, <32 x i8> %high.single)
  %counts.single = add <32 x i8> %lc.single, %hc.single
  %words.single = call <4 x i64> @llvm.x86.avx2.psad.bw(<32 x i8> %counts.single, <32 x i8> zeroinitializer)
  %updated.single = add <4 x i64> %a, %words.single
  br label %reduce

reduce:
  %final.a = phi <4 x i64> [ %a, %single.test ], [ %updated.single, %single ]
  %updated = add <4 x i64> %final.a, %b
  %total = call i64 @llvm.vector.reduce.add.v4i64(<4 x i64> %updated)
  br label %tail.test

tail.test:
  %base = phi i64 [ 0, %query ], [ %total, %reduce ]
  %has.tail = icmp ult i64 %limit, %end
  br i1 %has.tail, label %tail, label %low.test

tail:
  %k = phi i64 [ %limit, %tail.test ], [ %next.k, %tail ]
  %acc = phi i64 [ %base, %tail.test ], [ %added, %tail ]
  %tp = getelementptr i64, ptr %x, i64 %k
  %word = load i64, ptr %tp, align 8
  %pc = call i64 @llvm.ctpop.i64(i64 %word)
  %added = add i64 %acc, %pc
  %next.k = add i64 %k, 1
  %more.tail = icmp ult i64 %next.k, %end
  br i1 %more.tail, label %tail, label %low.test

low.test:
  %full = phi i64 [ %base, %tail.test ], [ %added, %tail ]
  %lbits = and i64 %lo, 63
  %has.low = icmp ne i64 %lbits, 0
  br i1 %has.low, label %subtract, label %high.test

subtract:
  %xp.lo = getelementptr i64, ptr %x, i64 %first
  %xl = load i64, ptr %xp.lo, align 8
  %lpower = shl i64 1, %lbits
  %lmask = sub i64 %lpower, 1
  %excluded = and i64 %xl, %lmask
  %minus = call i64 @llvm.ctpop.i64(i64 %excluded)
  %adjusted = sub i64 %full, %minus
  br label %high.test

high.test:
  %partial = phi i64 [ %full, %low.test ], [ %adjusted, %subtract ]
  %hbits = and i64 %hi, 63
  %has.high = icmp ne i64 %hbits, 0
  br i1 %has.high, label %prefix, label %emit

prefix:
  %xp.hi = getelementptr i64, ptr %x, i64 %end
  %xh = load i64, ptr %xp.hi, align 8
  %hpower = shl i64 1, %hbits
  %hmask = sub i64 %hpower, 1
  %included = and i64 %xh, %hmask
  %plus = call i64 @llvm.ctpop.i64(i64 %included)
  %result = add i64 %partial, %plus
  br label %emit

emit:
  %answer = phi i64 [ %partial, %high.test ], [ %result, %prefix ]
  %count = trunc i64 %answer to i32
  %dst = getelementptr i32, ptr %out, i64 %j
  store i32 %count, ptr %dst, align 4
  %next.j = add i64 %j, 1
  %again = icmp ult i64 %next.j, %m
  br i1 %again, label %query, label %done

done:
  ret void
}
