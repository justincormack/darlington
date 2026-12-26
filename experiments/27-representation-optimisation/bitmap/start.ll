declare i64 @llvm.ctpop.i64(i64)

define internal i32 @partial(ptr %x, i32 %bit) alwaysinline {
entry:
  %offset = and i32 %bit, 63
  %aligned = icmp eq i32 %offset, 0
  br i1 %aligned, label %done, label %read
read:
  %idx = lshr i32 %bit, 6
  %addr = getelementptr i64, ptr %x, i32 %idx
  %word = load i64, ptr %addr, align 8
  %b = zext i32 %offset to i64
  %top = shl i64 1, %b
  %mask = sub i64 %top, 1
  %part = and i64 %word, %mask
  %bits = call i64 @llvm.ctpop.i64(i64 %part)
  %ct = trunc i64 %bits to i32
  ret i32 %ct
done:
  ret i32 0
}

define void @work(ptr readonly %x, i64 %n, ptr readonly %q, i64 %m, ptr %out, ptr %scratch) {
entry:
  %none = icmp eq i64 %m, 0
  br i1 %none, label %done, label %query
query:
  %j = phi i64 [0, %entry], [%next, %emit]
  %a = getelementptr i64, ptr %q, i64 %j
  %b = getelementptr i32, ptr %a, i32 1
  %lo = load i32, ptr %a, align 4
  %hi = load i32, ptr %b, align 4
  %first = lshr i32 %lo, 6
  %end = lshr i32 %hi, 6
  %pa = call i32 @partial(ptr %x, i32 %lo)
  %pb = call i32 @partial(ptr %x, i32 %hi)
  %diff = sub i32 %pb, %pa
  br label %scan
scan:
  %i = phi i32 [%first, %query], [%inc, %step]
  %s = phi i32 [%diff, %query], [%sum, %step]
  %more = icmp ult i32 %i, %end
  br i1 %more, label %step, label %emit
step:
  %addr = getelementptr i64, ptr %x, i32 %i
  %word = load i64, ptr %addr, align 8
  %ones = call i64 @llvm.ctpop.i64(i64 %word)
  %ct = trunc i64 %ones to i32
  %sum = add i32 %s, %ct
  %inc = add i32 %i, 1
  br label %scan
emit:
  %d = getelementptr i32, ptr %out, i64 %j
  store i32 %s, ptr %d, align 4
  %next = add i64 %j, 1
  %again = icmp ult i64 %next, %m
  br i1 %again, label %query, label %done
done:
  ret void
}
