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
  %has.blocks = icmp ne i64 %end, 0
  br i1 %has.blocks, label %block, label %reduce

block:
  %i = phi i64 [ 0, %entry ], [ %next.i, %block ]
  %count = phi i64 [ 0, %entry ], [ %next.count, %block ]
  %sums = phi <4 x i64> [ zeroinitializer, %entry ], [ %next.sums, %block ]

  %src = getelementptr i64, ptr %x, i64 %i
  %words = load <4 x i64>, ptr %src, align 8
  %signs = shl <4 x i64> %words, <i64 63, i64 63, i64 63, i64 63>
  %pd = bitcast <4 x i64> %signs to <4 x double>
  %bits = call i32 @llvm.x86.avx.movmsk.pd.256(<4 x double> %pd)
  %mask = zext i32 %bits to i64

  %row = getelementptr [16 x <8 x i8>], ptr @selectors, i64 0, i64 %mask
  %bytes = load <8 x i8>, ptr %row, align 8
  %selectors32 = zext <8 x i8> %bytes to <8 x i32>
  %data32 = bitcast <4 x i64> %words to <8 x i32>
  %data.field = insertvalue { <8 x i32>, <8 x i32> } zeroinitializer, <8 x i32> %data32, 0
  %operands = insertvalue { <8 x i32>, <8 x i32> } %data.field, <8 x i32> %selectors32, 1
  %dwords = extractvalue { <8 x i32>, <8 x i32> } %operands, 0
  %indices = extractvalue { <8 x i32>, <8 x i32> } %operands, 1
  %packed = call <8 x i32> @llvm.x86.avx2.permd(<8 x i32> %dwords, <8 x i32> %indices)
  %dst = getelementptr i64, ptr %out, i64 %count
  store <8 x i32> %packed, ptr %dst, align 8
  %kept = call i64 @llvm.ctpop.i64(i64 %mask)
  %next.count = add i64 %count, %kept

  %keep = ashr <4 x i64> %signs, <i64 63, i64 63, i64 63, i64 63>
  %retained = and <4 x i64> %words, %keep
  %next.sums = add <4 x i64> %sums, %retained
  %next.i = add i64 %i, 4
  %more = icmp ult i64 %next.i, %end
  br i1 %more, label %block, label %reduce

reduce:
  %prefix = phi i64 [ 0, %entry ], [ %next.count, %block ]
  %lanes = phi <4 x i64> [ zeroinitializer, %entry ], [ %next.sums, %block ]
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
