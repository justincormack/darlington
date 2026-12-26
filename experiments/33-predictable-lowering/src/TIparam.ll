target triple = "x86_64-unknown-linux-gnu"

declare i64 @llvm.ctpop.i64(i64)

define internal i64 @diff(i64 %old, i64 %new) noinline nounwind {
entry:
  %bits = xor i64 %old, %new
  %count = call i64 @llvm.ctpop.i64(i64 %bits)
  ret i64 %count
}

define internal i64 @advance(i64 %index, i64 %stride) alwaysinline nounwind {
entry:
  %result = add i64 %index, %stride
  ret i64 %result
}

define i64 @work(ptr %x, i64 %n) nounwind {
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
  %prev = phi i64 [ %first, %start ], [ %word, %loop ]
  %sum = phi i64 [ 0, %start ], [ %total, %loop ]
  %addr = getelementptr i64, ptr %x, i64 %i
  %word = load i64, ptr %addr, align 8
  %delta = call i64 @diff(i64 %prev, i64 %word)
  %total = add i64 %sum, %delta
  %next = call i64 @advance(i64 %i, i64 1)
  %done = icmp eq i64 %next, %n
  br i1 %done, label %exit, label %loop

exit:
  ret i64 %total
}
