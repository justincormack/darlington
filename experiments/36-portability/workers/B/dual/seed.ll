; Copy n words and return the length up through the highest nonzero word.
define i64 @seed(ptr %d, ptr %a, i64 %n) nounwind {
entry:
  %empty = icmp eq i64 %n, 0
  br i1 %empty, label %exit, label %copy

copy:
  %i = phi i64 [0, %entry], [%next, %copy]
  %len = phi i64 [0, %entry], [%updated, %copy]
  %src = getelementptr i64, ptr %a, i64 %i
  %dst = getelementptr i64, ptr %d, i64 %i
  %word = load i64, ptr %src, align 8
  store i64 %word, ptr %dst, align 8
  %next = add nuw i64 %i, 1
  %zero = icmp eq i64 %word, 0
  %updated = select i1 %zero, i64 %len, i64 %next
  %done = icmp eq i64 %next, %n
  br i1 %done, label %exit, label %copy, !llvm.loop !0

exit:
  %result = phi i64 [0, %entry], [%updated, %copy]
  ret i64 %result
}
!0 = distinct !{!0, !1, !2}
!1 = !{!"llvm.loop.unroll.disable"}
!2 = !{!"llvm.loop.vectorize.enable", i1 false}
