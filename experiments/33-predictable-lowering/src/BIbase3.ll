target triple = "x86_64-unknown-linux-gnu"

declare <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8>, <32 x i8>)
declare <4 x i64> @llvm.x86.avx2.psad.bw(<32 x i8>, <32 x i8>)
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
  %j = phi i64 [ 0, %entry ], [ %next.j, %store ]
  %offset = shl i64 %j, 1
  %lo.ptr = getelementptr i32, ptr %q, i64 %offset
  %hi.ptr = getelementptr i32, ptr %lo.ptr, i64 1
  %lo32 = load i32, ptr %lo.ptr, align 4
  %hi32 = load i32, ptr %hi.ptr, align 4
  %lo = zext i32 %lo32 to i64
  %hi = zext i32 %hi32 to i64
  %first = lshr i64 %lo, 6
  %end = lshr i64 %hi, 6
  %length = sub i64 %end, %first
  %bulk = and i64 %length, -4
  %stop = add i64 %first, %bulk
  %has.vector = icmp ne i64 %bulk, 0
  br i1 %has.vector, label %vector, label %tail.check

vector:
  %i = phi i64 [ %first, %query ], [ %next.i, %vector ]
  %sums = phi <4 x i64> [ zeroinitializer, %query ], [ %updated, %vector ]
  %block.ptr = getelementptr i64, ptr %x, i64 %i
  %bytes = load <32 x i8>, ptr %block.ptr, align 8
  %low = and <32 x i8> %bytes, splat (i8 15)
  %pairs = bitcast <32 x i8> %bytes to <16 x i16>
  %shifted = lshr <16 x i16> %pairs, splat (i16 4)
  %shift.bytes = bitcast <16 x i16> %shifted to <32 x i8>
  %high = and <32 x i8> %shift.bytes, splat (i8 15)
  %a = call <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8> %table, <32 x i8> %low)
  %b = call <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8> %table, <32 x i8> %high)
  %counts = add <32 x i8> %a, %b
  %words = call <4 x i64> @llvm.x86.avx2.psad.bw(<32 x i8> %counts, <32 x i8> zeroinitializer)
  %updated = add <4 x i64> %sums, %words
  %next.i = add i64 %i, 4
  %more.blocks = icmp ult i64 %next.i, %stop
  br i1 %more.blocks, label %vector, label %reduce

reduce:
  %lower = shufflevector <4 x i64> %updated, <4 x i64> zeroinitializer, <2 x i32> <i32 0, i32 1>
  %upper = shufflevector <4 x i64> %updated, <4 x i64> zeroinitializer, <2 x i32> <i32 2, i32 3>
  %fold = add <2 x i64> %lower, %upper
  %even = extractelement <2 x i64> %fold, i64 0
  %odd = extractelement <2 x i64> %fold, i64 1
  %total = add i64 %even, %odd
  br label %tail.check

tail.check:
  %base = phi i64 [ 0, %query ], [ %total, %reduce ]
  %has.tail = icmp ult i64 %stop, %end
  br i1 %has.tail, label %tail, label %low.check

tail:
  %k = phi i64 [ %stop, %tail.check ], [ %next.k, %tail ]
  %sum = phi i64 [ %base, %tail.check ], [ %added, %tail ]
  %word.ptr = getelementptr i64, ptr %x, i64 %k
  %word = load i64, ptr %word.ptr, align 8
  %bits = call i64 @llvm.ctpop.i64(i64 %word)
  %added = add i64 %sum, %bits
  %next.k = add i64 %k, 1
  %more.words = icmp ult i64 %next.k, %end
  br i1 %more.words, label %tail, label %low.check

low.check:
  %whole = phi i64 [ %base, %tail.check ], [ %added, %tail ]
  %lr = and i64 %lo, 63
  %trim = icmp ne i64 %lr, 0
  br i1 %trim, label %low.prefix, label %high.check

low.prefix:
  %lp = getelementptr i64, ptr %x, i64 %first
  %lw = load i64, ptr %lp, align 8
  %lbit = shl i64 1, %lr
  %lmask = sub i64 %lbit, 1
  %excluded = and i64 %lw, %lmask
  %subtract = call i64 @llvm.ctpop.i64(i64 %excluded)
  %trimmed = sub i64 %whole, %subtract
  br label %high.check

high.check:
  %partial = phi i64 [ %whole, %low.check ], [ %trimmed, %low.prefix ]
  %hr = and i64 %hi, 63
  %extend = icmp ne i64 %hr, 0
  br i1 %extend, label %high.prefix, label %store

high.prefix:
  %hp = getelementptr i64, ptr %x, i64 %end
  %hw = load i64, ptr %hp, align 8
  %hbit = shl i64 1, %hr
  %hmask = sub i64 %hbit, 1
  %included = and i64 %hw, %hmask
  %extra = call i64 @llvm.ctpop.i64(i64 %included)
  %extended = add i64 %partial, %extra
  br label %store

store:
  %answer = phi i64 [ %partial, %high.check ], [ %extended, %high.prefix ]
  %result = trunc i64 %answer to i32
  %dst = getelementptr i32, ptr %out, i64 %j
  store i32 %result, ptr %dst, align 4
  %next.j = add i64 %j, 1
  %more.queries = icmp ult i64 %next.j, %m
  br i1 %more.queries, label %query, label %done

done:
  ret void
}
