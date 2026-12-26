target triple = "x86_64-unknown-linux-gnu"

; Each selected qword contributes its low and high dword, in that order.
; Uncommitted lanes repeat the first input qword.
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
declare i64 @llvm.vector.reduce.add.v4i64(<4 x i64>)

define { i64, i64 } @work(ptr noalias readonly %x, i64 %n, ptr noalias writeonly %out) nounwind {
entry:
  %limit = and i64 %n, -4
  %empty = icmp eq i64 %limit, 0
  br i1 %empty, label %reduce, label %blocks

blocks:
  %i = phi i64 [ 0, %entry ], [ %next.i, %blocks ]
  %count = phi i64 [ 0, %entry ], [ %next.count, %blocks ]
  %sums = phi <4 x i64> [ zeroinitializer, %entry ], [ %next.sums, %blocks ]

  %src = getelementptr i64, ptr %x, i64 %i
  %words = load <4 x i64>, ptr %src, align 8
  %signs = shl <4 x i64> %words, <i64 63, i64 63, i64 63, i64 63>
  %bits = bitcast <4 x i64> %signs to <4 x double>
  %mask = call i32 @llvm.x86.avx.movmsk.pd.256(<4 x double> %bits)
  %m = zext i32 %mask to i64

  %row = getelementptr [16 x <8 x i8>], ptr @selectors, i64 0, i64 %m
  %bytes = load <8 x i8>, ptr %row, align 8
  %indices = zext <8 x i8> %bytes to <8 x i32>
  %dwords = bitcast <4 x i64> %words to <8 x i32>
  %packed = call <8 x i32> @llvm.x86.avx2.permd(<8 x i32> %dwords, <8 x i32> %indices)
  %dst = getelementptr i64, ptr %out, i64 %count
  store <8 x i32> %packed, ptr %dst, align 8
  %taken = call i64 @llvm.ctpop.i64(i64 %m)
  %next.count = add i64 %count, %taken

  %keep.mask = ashr <4 x i64> %signs, <i64 63, i64 63, i64 63, i64 63>
  %kept = and <4 x i64> %words, %keep.mask
  %next.sums = add <4 x i64> %sums, %kept
  %next.i = add i64 %i, 4
  %more = icmp ult i64 %next.i, %limit
  br i1 %more, label %blocks, label %reduce

reduce:
  %prefix = phi i64 [ 0, %entry ], [ %next.count, %blocks ]
  %lanes = phi <4 x i64> [ zeroinitializer, %entry ], [ %next.sums, %blocks ]
  %total = call i64 @llvm.vector.reduce.add.v4i64(<4 x i64> %lanes)
  %has.tail = icmp ult i64 %limit, %n
  br i1 %has.tail, label %tail, label %done

tail:
  %j = phi i64 [ %limit, %reduce ], [ %next.j, %advance ]
  %k = phi i64 [ %prefix, %reduce ], [ %next.k, %advance ]
  %sum = phi i64 [ %total, %reduce ], [ %next.sum, %advance ]
  %p = getelementptr i64, ptr %x, i64 %j
  %word = load i64, ptr %p, align 8
  %odd = trunc i64 %word to i1
  br i1 %odd, label %keep, label %advance

keep:
  %q = getelementptr i64, ptr %out, i64 %k
  store i64 %word, ptr %q, align 8
  %inc = add i64 %k, 1
  %added = add i64 %sum, %word
  br label %advance

advance:
  %next.k = phi i64 [ %k, %tail ], [ %inc, %keep ]
  %next.sum = phi i64 [ %sum, %tail ], [ %added, %keep ]
  %next.j = add i64 %j, 1
  %again = icmp ult i64 %next.j, %n
  br i1 %again, label %tail, label %done

done:
  %final.count = phi i64 [ %prefix, %reduce ], [ %next.k, %advance ]
  %final.sum = phi i64 [ %total, %reduce ], [ %next.sum, %advance ]
  %result0 = insertvalue { i64, i64 } zeroinitializer, i64 %final.count, 0
  %result = insertvalue { i64, i64 } %result0, i64 %final.sum, 1
  ret { i64, i64 } %result
}
