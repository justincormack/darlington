target triple = "x86_64-unknown-linux-gnu"

declare i64 @llvm.ctpop.i64(i64)

define internal i64 @diff(i64 %old, i64 %new) noinline nounwind memory(none) {
entry:
  %changed = xor i64 %old, %new
  %count = call i64 @llvm.ctpop.i64(i64 %changed)
  ret i64 %count
}

define i64 @work(ptr nocapture readonly %x, i64 %n) nounwind {
entry:
  %short = icmp ult i64 %n, 2
  br i1 %short, label %zero, label %start

zero:
  ret i64 0

start:
  %first = load i64, ptr %x, align 8
  br label %loop

loop:
  %i = phi i64 [ 1, %start ], [ %next, %loop ]
  %old = phi i64 [ %first, %start ], [ %new, %loop ]
  %sum = phi i64 [ 0, %start ], [ %total, %loop ]
  %addr = getelementptr i64, ptr %x, i64 %i
  %new = load i64, ptr %addr, align 8
  %bits = call i64 @diff(i64 %old, i64 %new)
  %total = add i64 %sum, %bits
  %next = add i64 %i, 1
  %done = icmp eq i64 %next, %n
  br i1 %done, label %exit, label %loop

exit:
  ret i64 %total
}
