; Low n words of a[n] + b[m], with the overflow word as result.
; d may equal a. All reads precede the corresponding store.
define i64 @step(ptr %d, ptr %a, ptr %b, i64 %n, i64 %m) nounwind {
entry:
  %empty = icmp eq i64 %m, 0
  br i1 %empty, label %split, label %common

common:
  %i = phi i64 [0, %entry], [%next, %common]
  %carry = phi i64 [0, %entry], [%high, %common]
  %pa = getelementptr i64, ptr %a, i64 %i
  %pb = getelementptr i64, ptr %b, i64 %i
  %pd = getelementptr i64, ptr %d, i64 %i
  %u = load i64, ptr %pa, align 8
  %v = load i64, ptr %pb, align 8
  %x = zext i64 %u to i128
  %y = zext i64 %v to i128
  %c = zext i64 %carry to i128
  %xy = add nuw i128 %x, %y
  %sum = add nuw i128 %xy, %c
  %low = trunc i128 %sum to i64
  %upper = lshr i128 %sum, 64
  %high = trunc i128 %upper to i64
  store i64 %low, ptr %pd, align 8
  %next = add nuw i64 %i, 1
  %done = icmp eq i64 %next, %m
  br i1 %done, label %split, label %common, !llvm.loop !0

split:
  %mid = phi i64 [0, %entry], [%high, %common]
  %equal = icmp eq i64 %n, %m
  br i1 %equal, label %exit, label %tail

tail:
  %j = phi i64 [%m, %split], [%nextj, %tail]
  %rest = phi i64 [%mid, %split], [%spill, %tail]
  %src = getelementptr i64, ptr %a, i64 %j
  %dst = getelementptr i64, ptr %d, i64 %j
  %word = load i64, ptr %src, align 8
  %value = add i64 %word, %rest
  %overflow = icmp ult i64 %value, %word
  %spill = zext i1 %overflow to i64
  store i64 %value, ptr %dst, align 8
  %nextj = add nuw i64 %j, 1
  %last = icmp eq i64 %nextj, %n
  br i1 %last, label %exit, label %tail, !llvm.loop !2

exit:
  %result = phi i64 [%mid, %split], [%spill, %tail]
  ret i64 %result
}
!0 = distinct !{!0, !1}
!1 = !{!"llvm.loop.unroll.disable"}
!2 = distinct !{!2, !1}
