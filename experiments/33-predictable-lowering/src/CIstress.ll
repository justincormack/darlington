target triple = "x86_64-unknown-linux-gnu"

; Each set bit contributes its low and high dword indices. Pad with lane 0.
@selectors = private unnamed_addr constant [16 x <8 x i8>] [
  <8 x i8> <i8 0, i8 1, i8 0, i8 1, i8 0, i8 1, i8 0, i8 1>,
  <8 x i8> <i8 0, i8 1, i8 0, i8 1, i8 0, i8 1, i8 0, i8 1>,
  <8 x i8> <i8 2, i8 3, i8 0, i8 1, i8 0, i8 1, i8 0, i8 1>,
  <8 x i8> <i8 0, i8 1, i8 2, i8 3, i8 0, i8 1, i8 0, i8 1>,
  <8 x i8> <i8 4, i8 5, i8 0, i8 1, i8 0, i8 1, i8 0, i8 1>,
  <8 x i8> <i8 0, i8 1, i8 4, i8 5, i8 0, i8 1, i8 0, i8 1>,
  <8 x i8> <i8 2, i8 3, i8 4, i8 5, i8 0, i8 1, i8 0, i8 1>,
  <8 x i8> <i8 0, i8 1, i8 2, i8 3, i8 4, i8 5, i8 0, i8 1>,
  <8 x i8> <i8 6, i8 7, i8 0, i8 1, i8 0, i8 1, i8 0, i8 1>,
  <8 x i8> <i8 0, i8 1, i8 6, i8 7, i8 0, i8 1, i8 0, i8 1>,
  <8 x i8> <i8 2, i8 3, i8 6, i8 7, i8 0, i8 1, i8 0, i8 1>,
  <8 x i8> <i8 0, i8 1, i8 2, i8 3, i8 6, i8 7, i8 0, i8 1>,
  <8 x i8> <i8 4, i8 5, i8 6, i8 7, i8 0, i8 1, i8 0, i8 1>,
  <8 x i8> <i8 0, i8 1, i8 4, i8 5, i8 6, i8 7, i8 0, i8 1>,
  <8 x i8> <i8 2, i8 3, i8 4, i8 5, i8 6, i8 7, i8 0, i8 1>,
  <8 x i8> <i8 0, i8 1, i8 2, i8 3, i8 4, i8 5, i8 6, i8 7>
], align 8

declare i32 @llvm.x86.avx.movmsk.pd.256(<4 x double>)
declare <8 x i32> @llvm.x86.avx2.permd(<8 x i32>, <8 x i32>)
declare i64 @llvm.ctpop.i64(i64)

define { i64, i64 } @work(ptr noalias readonly %x, i64 %n, ptr noalias writeonly %out) nounwind {
entry:
  %end = and i64 %n, -4
  %pair.end = and i64 %n, -8
  %has.pairs = icmp ne i64 %pair.end, 0
  br i1 %has.pairs, label %block, label %check.single

block:
  %i = phi i64 [ 0, %entry ], [ %next.i, %block ]
  %count = phi i64 [ 0, %entry ], [ %next.count.second, %block ]
  %sums.first = phi <4 x i64> [ zeroinitializer, %entry ], [ %next.sums.first, %block ]
  %sums.second = phi <4 x i64> [ zeroinitializer, %entry ], [ %next.sums.second, %block ]

  %src.first = getelementptr i64, ptr %x, i64 %i
  %words.first = load <4 x i64>, ptr %src.first, align 8
  %signs.first = shl <4 x i64> %words.first, <i64 63, i64 63, i64 63, i64 63>
  %pd.first = bitcast <4 x i64> %signs.first to <4 x double>
  %bits.first = call i32 @llvm.x86.avx.movmsk.pd.256(<4 x double> %pd.first)
  %mask.first = zext i32 %bits.first to i64

  %row.first = getelementptr [16 x <8 x i8>], ptr @selectors, i64 0, i64 %mask.first
  %bytes.first = load <8 x i8>, ptr %row.first, align 8
  %indices.first = zext <8 x i8> %bytes.first to <8 x i32>
  %dwords.first = bitcast <4 x i64> %words.first to <8 x i32>
  %packed.first = call <8 x i32> @llvm.x86.avx2.permd(<8 x i32> %dwords.first, <8 x i32> %indices.first)
  %dst.first = getelementptr i64, ptr %out, i64 %count
  store <8 x i32> %packed.first, ptr %dst.first, align 8
  %kept.first = call i64 @llvm.ctpop.i64(i64 %mask.first)
  %next.count.first = add i64 %count, %kept.first

  %keep.first = ashr <4 x i64> %signs.first, <i64 63, i64 63, i64 63, i64 63>
  %retained.first = and <4 x i64> %words.first, %keep.first
  %next.sums.first = add <4 x i64> %sums.first, %retained.first

  ; Start the second store at the first group's committed prefix.
  %second.i = add i64 %i, 4
  %src.second = getelementptr i64, ptr %x, i64 %second.i
  %words.second = load <4 x i64>, ptr %src.second, align 8
  %signs.second = shl <4 x i64> %words.second, <i64 63, i64 63, i64 63, i64 63>
  %pd.second = bitcast <4 x i64> %signs.second to <4 x double>
  %bits.second = call i32 @llvm.x86.avx.movmsk.pd.256(<4 x double> %pd.second)
  %mask.second = zext i32 %bits.second to i64

  %row.second = getelementptr [16 x <8 x i8>], ptr @selectors, i64 0, i64 %mask.second
  %bytes.second = load <8 x i8>, ptr %row.second, align 8
  %indices.second = zext <8 x i8> %bytes.second to <8 x i32>
  %dwords.second = bitcast <4 x i64> %words.second to <8 x i32>
  %packed.second = call <8 x i32> @llvm.x86.avx2.permd(<8 x i32> %dwords.second, <8 x i32> %indices.second)
  %dst.second = getelementptr i64, ptr %out, i64 %next.count.first
  store <8 x i32> %packed.second, ptr %dst.second, align 8
  %kept.second = call i64 @llvm.ctpop.i64(i64 %mask.second)
  %next.count.second = add i64 %next.count.first, %kept.second

  %keep.second = ashr <4 x i64> %signs.second, <i64 63, i64 63, i64 63, i64 63>
  %retained.second = and <4 x i64> %words.second, %keep.second
  %next.sums.second = add <4 x i64> %sums.second, %retained.second

  %next.i = add i64 %second.i, 4
  %more = icmp ult i64 %next.i, %pair.end
  br i1 %more, label %block, label %check.single

check.single:
  %pair.count = phi i64 [ 0, %entry ], [ %next.count.second, %block ]
  %first.total = phi <4 x i64> [ zeroinitializer, %entry ], [ %next.sums.first, %block ]
  %second.total = phi <4 x i64> [ zeroinitializer, %entry ], [ %next.sums.second, %block ]
  %has.single = icmp ult i64 %pair.end, %end
  br i1 %has.single, label %single, label %reduce

single:
  %src.single = getelementptr i64, ptr %x, i64 %pair.end
  %words.single = load <4 x i64>, ptr %src.single, align 8
  %signs.single = shl <4 x i64> %words.single, <i64 63, i64 63, i64 63, i64 63>
  %pd.single = bitcast <4 x i64> %signs.single to <4 x double>
  %bits.single = call i32 @llvm.x86.avx.movmsk.pd.256(<4 x double> %pd.single)
  %mask.single = zext i32 %bits.single to i64

  %row.single = getelementptr [16 x <8 x i8>], ptr @selectors, i64 0, i64 %mask.single
  %bytes.single = load <8 x i8>, ptr %row.single, align 8
  %indices.single = zext <8 x i8> %bytes.single to <8 x i32>
  %dwords.single = bitcast <4 x i64> %words.single to <8 x i32>
  %packed.single = call <8 x i32> @llvm.x86.avx2.permd(<8 x i32> %dwords.single, <8 x i32> %indices.single)
  %dst.single = getelementptr i64, ptr %out, i64 %pair.count
  store <8 x i32> %packed.single, ptr %dst.single, align 8
  %kept.single = call i64 @llvm.ctpop.i64(i64 %mask.single)
  %next.count.single = add i64 %pair.count, %kept.single

  %keep.single = ashr <4 x i64> %signs.single, <i64 63, i64 63, i64 63, i64 63>
  %retained.single = and <4 x i64> %words.single, %keep.single
  %next.sums.single = add <4 x i64> %first.total, %retained.single
  br label %reduce

reduce:
  %prefix = phi i64 [ %pair.count, %check.single ], [ %next.count.single, %single ]
  %first.final = phi <4 x i64> [ %first.total, %check.single ], [ %next.sums.single, %single ]
  %lanes = add <4 x i64> %first.final, %second.total
  %lo = shufflevector <4 x i64> %lanes, <4 x i64> zeroinitializer, <2 x i32> <i32 0, i32 1>
  %hi = shufflevector <4 x i64> %lanes, <4 x i64> zeroinitializer, <2 x i32> <i32 2, i32 3>
  %pairs = add <2 x i64> %lo, %hi
  %a = extractelement <2 x i64> %pairs, i32 0
  %b = extractelement <2 x i64> %pairs, i32 1
  %subtotal = add i64 %a, %b
  %has.tail = icmp ult i64 %end, %n
  br i1 %has.tail, label %tail, label %done

tail:
  %j = phi i64 [ %end, %reduce ], [ %next.j, %advance ]
  %cursor = phi i64 [ %prefix, %reduce ], [ %next.cursor, %advance ]
  %sum = phi i64 [ %subtotal, %reduce ], [ %next.sum, %advance ]
  %p = getelementptr i64, ptr %x, i64 %j
  %word = load i64, ptr %p, align 8
  %odd = trunc i64 %word to i1
  br i1 %odd, label %append, label %advance

append:
  %q = getelementptr i64, ptr %out, i64 %cursor
  store i64 %word, ptr %q, align 8
  %inc = add i64 %cursor, 1
  %added = add i64 %sum, %word
  br label %advance

advance:
  %next.cursor = phi i64 [ %cursor, %tail ], [ %inc, %append ]
  %next.sum = phi i64 [ %sum, %tail ], [ %added, %append ]
  %next.j = add i64 %j, 1
  %remaining = icmp ult i64 %next.j, %n
  br i1 %remaining, label %tail, label %done

done:
  %final.count = phi i64 [ %prefix, %reduce ], [ %next.cursor, %advance ]
  %final.sum = phi i64 [ %subtotal, %reduce ], [ %next.sum, %advance ]
  %first = insertvalue { i64, i64 } zeroinitializer, i64 %final.count, 0
  %result = insertvalue { i64, i64 } %first, i64 %final.sum, 1
  ret { i64, i64 } %result
}
