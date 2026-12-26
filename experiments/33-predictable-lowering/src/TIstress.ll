target triple = "x86_64-unknown-linux-gnu"

declare i64 @llvm.ctpop.i64(i64)

define internal i64 @diff(i64 %old, i64 %new) noinline nounwind {
entry:
  %bits = xor i64 %old, %new
  %count = call i64 @llvm.ctpop.i64(i64 %bits)
  ret i64 %count
}

define i64 @work(ptr %x, i64 %n) nounwind {
entry:
  %short = icmp ult i64 %n, 2
  br i1 %short, label %zero, label %start

zero:
  ret i64 0

start:
  %first = load i64, ptr %x, align 8
  %two = icmp eq i64 %n, 2
  br i1 %two, label %tail, label %loop

loop:
  %i = phi i64 [ 1, %start ], [ %next, %loop ]
  %prev = phi i64 [ %first, %start ], [ %word1, %loop ]
  %sum0 = phi i64 [ 0, %start ], [ %total0, %loop ]
  %sum1 = phi i64 [ 0, %start ], [ %total1, %loop ]
  %addr0 = getelementptr i64, ptr %x, i64 %i
  %word0 = load i64, ptr %addr0, align 8
  %delta0 = call i64 @diff(i64 %prev, i64 %word0)
  %total0 = add i64 %sum0, %delta0
  %j = add i64 %i, 1
  %addr1 = getelementptr i64, ptr %x, i64 %j
  %word1 = load i64, ptr %addr1, align 8
  %delta1 = call i64 @diff(i64 %word0, i64 %word1)
  %total1 = add i64 %sum1, %delta1
  %next = add i64 %j, 1
  %remaining = sub i64 %n, %next
  %more = icmp uge i64 %remaining, 2
  br i1 %more, label %loop, label %finish

finish:
  %done = icmp eq i64 %remaining, 0
  br i1 %done, label %exit, label %tail

tail:
  %last = phi i64 [ 1, %start ], [ %next, %finish ]
  %before = phi i64 [ %first, %start ], [ %word1, %finish ]
  %a = phi i64 [ 0, %start ], [ %total0, %finish ]
  %b = phi i64 [ 0, %start ], [ %total1, %finish ]
  %addr = getelementptr i64, ptr %x, i64 %last
  %word = load i64, ptr %addr, align 8
  %delta = call i64 @diff(i64 %before, i64 %word)
  %updated = add i64 %a, %delta
  br label %exit

exit:
  %left = phi i64 [ %total0, %finish ], [ %updated, %tail ]
  %right = phi i64 [ %total1, %finish ], [ %b, %tail ]
  %total = add i64 %left, %right
  ret i64 %total
}
