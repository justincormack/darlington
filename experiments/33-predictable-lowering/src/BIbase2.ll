target triple = "x86_64-unknown-linux-gnu"

declare <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8>, <32 x i8>)
declare <4 x i64> @llvm.x86.avx2.psad.bw(<32 x i8>, <32 x i8>)
declare i64 @llvm.vector.reduce.add.v4i64(<4 x i64>)
declare i64 @llvm.ctpop.i64(i64)

define void @work(ptr noalias readonly %x, i64 %n, ptr noalias readonly %q, i64 %m, ptr noalias writeonly %out, ptr %scratch) nounwind {
entry:
  %table = shufflevector <16 x i8> <i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3,
                                   i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4>,
                         <16 x i8> zeroinitializer,
                         <32 x i32> <i32 0, i32 1, i32 2, i32 3, i32 4, i32 5, i32 6, i32 7,
                                     i32 8, i32 9, i32 10, i32 11, i32 12, i32 13, i32 14, i32 15,
                                     i32 0, i32 1, i32 2, i32 3, i32 4, i32 5, i32 6, i32 7,
                                     i32 8, i32 9, i32 10, i32 11, i32 12, i32 13, i32 14, i32 15>
  %empty = icmp eq i64 %m, 0
  br i1 %empty, label %done, label %query

query:
  %j = phi i64 [ 0, %entry ], [ %j.next, %store ]
  %pair = shl i64 %j, 1
  %lp = getelementptr i32, ptr %q, i64 %pair
  %hp = getelementptr i32, ptr %lp, i64 1
  %lo32 = load i32, ptr %lp, align 4
  %hi32 = load i32, ptr %hp, align 4
  %lo = zext i32 %lo32 to i64
  %hi = zext i32 %hi32 to i64
  %first = lshr i64 %lo, 6
  %end = lshr i64 %hi, 6
  %length = sub i64 %end, %first
  %bulk = and i64 %length, -4
  %limit = add i64 %first, %bulk
  %has.vector = icmp ne i64 %bulk, 0
  br i1 %has.vector, label %vector, label %tail.test

vector:
  %i = phi i64 [ %first, %query ], [ %i.next, %vector ]
  %sums = phi <4 x i64> [ zeroinitializer, %query ], [ %sums.next, %vector ]
  %vp = getelementptr i64, ptr %x, i64 %i
  %bytes = load <32 x i8>, ptr %vp, align 8
  %shorts = bitcast <32 x i8> %bytes to <16 x i16>
  %shifted = lshr <16 x i16> %shorts, splat (i16 4)
  %upper = bitcast <16 x i16> %shifted to <32 x i8>
  %low.idx = and <32 x i8> %bytes, splat (i8 15)
  %high.idx = and <32 x i8> %upper, splat (i8 15)
  %low.count = call <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8> %table, <32 x i8> %low.idx)
  %high.count = call <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8> %table, <32 x i8> %high.idx)
  %counts = add <32 x i8> %low.count, %high.count
  %words = call <4 x i64> @llvm.x86.avx2.psad.bw(<32 x i8> %counts, <32 x i8> zeroinitializer)
  %sums.next = add <4 x i64> %sums, %words
  %i.next = add i64 %i, 4
  %more.vector = icmp ult i64 %i.next, %limit
  br i1 %more.vector, label %vector, label %reduce

reduce:
  %total = call i64 @llvm.vector.reduce.add.v4i64(<4 x i64> %sums.next)
  br label %tail.test

tail.test:
  %base = phi i64 [ 0, %query ], [ %total, %reduce ]
  %has.tail = icmp ult i64 %limit, %end
  br i1 %has.tail, label %tail, label %low.test

tail:
  %k = phi i64 [ %limit, %tail.test ], [ %k.next, %tail ]
  %sum = phi i64 [ %base, %tail.test ], [ %sum.next, %tail ]
  %tp = getelementptr i64, ptr %x, i64 %k
  %word = load i64, ptr %tp, align 8
  %bits = call i64 @llvm.ctpop.i64(i64 %word)
  %sum.next = add i64 %sum, %bits
  %k.next = add i64 %k, 1
  %more.tail = icmp ult i64 %k.next, %end
  br i1 %more.tail, label %tail, label %low.test

low.test:
  %whole = phi i64 [ %base, %tail.test ], [ %sum.next, %tail ]
  %l = and i64 %lo, 63
  %has.low = icmp ne i64 %l, 0
  br i1 %has.low, label %subtract, label %high.test

subtract:
  %xp.low = getelementptr i64, ptr %x, i64 %first
  %x.low = load i64, ptr %xp.low, align 8
  %l.bit = shl i64 1, %l
  %l.mask = sub i64 %l.bit, 1
  %l.prefix = and i64 %x.low, %l.mask
  %excluded = call i64 @llvm.ctpop.i64(i64 %l.prefix)
  %adjusted = sub i64 %whole, %excluded
  br label %high.test

high.test:
  %partial = phi i64 [ %whole, %low.test ], [ %adjusted, %subtract ]
  %h = and i64 %hi, 63
  %has.high = icmp ne i64 %h, 0
  br i1 %has.high, label %append, label %store

append:
  %xp.high = getelementptr i64, ptr %x, i64 %end
  %x.high = load i64, ptr %xp.high, align 8
  %h.bit = shl i64 1, %h
  %h.mask = sub i64 %h.bit, 1
  %h.prefix = and i64 %x.high, %h.mask
  %included = call i64 @llvm.ctpop.i64(i64 %h.prefix)
  %result = add i64 %partial, %included
  br label %store

store:
  %answer = phi i64 [ %partial, %high.test ], [ %result, %append ]
  %answer32 = trunc i64 %answer to i32
  %op = getelementptr i32, ptr %out, i64 %j
  store i32 %answer32, ptr %op, align 4
  %j.next = add i64 %j, 1
  %again = icmp ult i64 %j.next, %m
  br i1 %again, label %query, label %done

done:
  ret void
}
