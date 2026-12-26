define {i64, i64} @work(ptr readonly %x, i64 %n, ptr %out) {
entry:
  %empty = icmp eq i64 %n, 0
  br i1 %empty, label %end, label %word
word:
  %i = phi i64 [0, %entry], [%nexti, %next]
  %k = phi i64 [0, %entry], [%count, %next]
  %s = phi i64 [0, %entry], [%sum, %next]
  %a = getelementptr i64, ptr %x, i64 %i
  %v = load i64, ptr %a, align 8
  %odd = trunc i64 %v to i1
  br i1 %odd, label %emit, label %next
emit:
  %d = getelementptr i64, ptr %out, i64 %k
  store i64 %v, ptr %d, align 8
  %k1 = add i64 %k, 1
  %s1 = add i64 %s, %v
  br label %next
next:
  %count = phi i64 [%k, %word], [%k1, %emit]
  %sum = phi i64 [%s, %word], [%s1, %emit]
  %nexti = add i64 %i, 1
  %more = icmp ult i64 %nexti, %n
  br i1 %more, label %word, label %end
end:
  %length = phi i64 [0, %entry], [%count, %next]
  %total = phi i64 [0, %entry], [%sum, %next]
  %r = insertvalue {i64,i64} poison, i64 %length, 0
  %r1 = insertvalue {i64,i64} %r, i64 %total, 1
  ret {i64,i64} %r1
}
