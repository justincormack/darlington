target triple = "x86_64-unknown-linux-gnu"

; Each selected qword contributes its low then high dword index.
@selectors = private unnamed_addr constant [16 x <8 x i8>] [
  <8 x i8> <i8 0, i8 1, i8 0, i8 1, i8 0, i8 1, i8 0, i8 1>, ; 0
  <8 x i8> <i8 0, i8 1, i8 0, i8 1, i8 0, i8 1, i8 0, i8 1>, ; 1
  <8 x i8> <i8 2, i8 3, i8 0, i8 1, i8 0, i8 1, i8 0, i8 1>, ; 2
  <8 x i8> <i8 0, i8 1, i8 2, i8 3, i8 0, i8 1, i8 0, i8 1>, ; 3
  <8 x i8> <i8 4, i8 5, i8 0, i8 1, i8 0, i8 1, i8 0, i8 1>, ; 4
  <8 x i8> <i8 0, i8 1, i8 4, i8 5, i8 0, i8 1, i8 0, i8 1>, ; 5
  <8 x i8> <i8 2, i8 3, i8 4, i8 5, i8 0, i8 1, i8 0, i8 1>, ; 6
  <8 x i8> <i8 0, i8 1, i8 2, i8 3, i8 4, i8 5, i8 0, i8 1>, ; 7
  <8 x i8> <i8 6, i8 7, i8 0, i8 1, i8 0, i8 1, i8 0, i8 1>, ; 8
  <8 x i8> <i8 0, i8 1, i8 6, i8 7, i8 0, i8 1, i8 0, i8 1>, ; 9
  <8 x i8> <i8 2, i8 3, i8 6, i8 7, i8 0, i8 1, i8 0, i8 1>, ; 10
  <8 x i8> <i8 0, i8 1, i8 2, i8 3, i8 6, i8 7, i8 0, i8 1>, ; 11
  <8 x i8> <i8 4, i8 5, i8 6, i8 7, i8 0, i8 1, i8 0, i8 1>, ; 12
  <8 x i8> <i8 0, i8 1, i8 4, i8 5, i8 6, i8 7, i8 0, i8 1>, ; 13
  <8 x i8> <i8 2, i8 3, i8 4, i8 5, i8 6, i8 7, i8 0, i8 1>, ; 14
  <8 x i8> <i8 0, i8 1, i8 2, i8 3, i8 4, i8 5, i8 6, i8 7> ; 15
], align 32

declare i32 @llvm.x86.avx.movmsk.pd.256(<4 x double>)
declare <8 x i32> @llvm.x86.avx2.permd(<8 x i32>, <8 x i32>)
declare i64 @llvm.ctpop.i64(i64)
declare i64 @llvm.vector.reduce.add.v4i64(<4 x i64>)

define { i64, i64 } @work(ptr noalias readonly %x, i64 %n, ptr noalias writeonly %out) nounwind {
entry:
  %end = and i64 %n, -4
  %small = icmp eq i64 %end, 0
  br i1 %small, label %reduce, label %groups

groups:
  %i = phi i64 [ 0, %entry ], [ %i.next, %groups ]
  %k = phi i64 [ 0, %entry ], [ %k.next, %groups ]
  %sums = phi <4 x i64> [ zeroinitializer, %entry ], [ %sums.next, %groups ]

  %src = getelementptr i64, ptr %x, i64 %i
  %words = load <4 x i64>, ptr %src, align 8
  %signs = shl <4 x i64> %words, <i64 63, i64 63, i64 63, i64 63>
  %bits = bitcast <4 x i64> %signs to <4 x double>
  %mask32 = call i32 @llvm.x86.avx.movmsk.pd.256(<4 x double> %bits)
  %mask = zext i32 %mask32 to i64

  %row = getelementptr [16 x <8 x i8>], ptr @selectors, i64 0, i64 %mask
  %bytes = load <8 x i8>, ptr %row, align 8
  %indices = zext <8 x i8> %bytes to <8 x i32>
  %dwords = bitcast <4 x i64> %words to <8 x i32>
  %packed = call <8 x i32> @llvm.x86.avx2.permd(<8 x i32> %dwords, <8 x i32> %indices)
  %dst = getelementptr i64, ptr %out, i64 %k
  store <8 x i32> %packed, ptr %dst, align 8
  %retained = call i64 @llvm.ctpop.i64(i64 %mask)
  %k.next = add i64 %k, %retained

  %keep = ashr <4 x i64> %signs, <i64 63, i64 63, i64 63, i64 63>
  %odd.words = and <4 x i64> %words, %keep
  %sums.next = add <4 x i64> %sums, %odd.words
  %i.next = add i64 %i, 4
  %finished = icmp eq i64 %i.next, %end
  br i1 %finished, label %reduce, label %groups

reduce:
  %prefix = phi i64 [ 0, %entry ], [ %k.next, %groups ]
  %lanes = phi <4 x i64> [ zeroinitializer, %entry ], [ %sums.next, %groups ]
  %total = call i64 @llvm.vector.reduce.add.v4i64(<4 x i64> %lanes)
  br label %tail

tail:
  %j = phi i64 [ %end, %reduce ], [ %j.next, %advance ]
  %count = phi i64 [ %prefix, %reduce ], [ %count.next, %advance ]
  %sum = phi i64 [ %total, %reduce ], [ %sum.next, %advance ]
  %done = icmp eq i64 %j, %n
  br i1 %done, label %return, label %read

read:
  %p = getelementptr i64, ptr %x, i64 %j
  %word = load i64, ptr %p, align 8
  %odd = trunc i64 %word to i1
  br i1 %odd, label %emit, label %advance

emit:
  %q = getelementptr i64, ptr %out, i64 %count
  store i64 %word, ptr %q, align 8
  %inc = add i64 %count, 1
  %added = add i64 %sum, %word
  br label %advance

advance:
  %count.next = phi i64 [ %count, %read ], [ %inc, %emit ]
  %sum.next = phi i64 [ %sum, %read ], [ %added, %emit ]
  %j.next = add i64 %j, 1
  br label %tail

return:
  %first = insertvalue { i64, i64 } zeroinitializer, i64 %count, 0
  %result = insertvalue { i64, i64 } %first, i64 %sum, 1
  ret { i64, i64 } %result
}
