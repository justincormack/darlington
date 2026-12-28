declare {i64, i1} @llvm.uadd.with.overflow.i64(i64, i64)
declare i64 @llvm.ctlz.i64(i64, i1 immarg)

define i64 @adc64(i64 %x, i64 %y, i64 %c, ptr %out) {
    %xy = call {i64, i1} @llvm.uadd.with.overflow.i64(i64 %x, i64 %y)
    %s = extractvalue {i64, i1} %xy, 0
    %c1 = extractvalue {i64, i1} %xy, 1
    %sc = call {i64, i1} @llvm.uadd.with.overflow.i64(i64 %s, i64 %c)
    %z = extractvalue {i64, i1} %sc, 0
    %c2 = extractvalue {i64, i1} %sc, 1
    store i64 %z, ptr %out, align 8
    %carry = or i1 %c1, %c2
    %rv = zext i1 %carry to i64
    ret i64 %rv
}

define i64 @hi64(i64 %x, i64 %y) {
    %a = zext i64 %x to i128
    %b = zext i64 %y to i128
    %p = mul i128 %a, %b
    %h = lshr i128 %p, 64
    %z = trunc i128 %h to i64
    ret i64 %z
}

define i64 @lz64(i64 %x) {
    %z = call i64 @llvm.ctlz.i64(i64 %x, i1 false)
    ret i64 %z
}

define i64 @mix64(i64 %x, i64 %y) {
    %a = zext i64 %x to i128
    %b = zext i64 %y to i128
    %p = mul i128 %a, %b
    %h = lshr i128 %p, 64
    %hi = trunc i128 %h to i64
    %clz = call i64 @llvm.ctlz.i64(i64 %y, i1 false)
    %z = add i64 %hi, %clz
    ret i64 %z
}

define i64 @words64(ptr %out, ptr %a, ptr %b, i64 %n, i64 %initial) {
entry:
    br label %test
test:
    %i = phi i64 [0, %entry], [%next, %body]
    %c = phi i64 [%initial, %entry], [%nc, %body]
    %done = icmp eq i64 %i, %n
    br i1 %done, label %exit, label %body
body:
    %pa = getelementptr i64, ptr %a, i64 %i
    %pb = getelementptr i64, ptr %b, i64 %i
    %po = getelementptr i64, ptr %out, i64 %i
    %x = load i64, ptr %pa, align 8
    %y = load i64, ptr %pb, align 8
    %xy = call {i64, i1} @llvm.uadd.with.overflow.i64(i64 %x, i64 %y)
    %s = extractvalue {i64, i1} %xy, 0
    %c1 = extractvalue {i64, i1} %xy, 1
    %sc = call {i64, i1} @llvm.uadd.with.overflow.i64(i64 %s, i64 %c)
    %z = extractvalue {i64, i1} %sc, 0
    %c2 = extractvalue {i64, i1} %sc, 1
    %carry = or i1 %c1, %c2
    %nc = zext i1 %carry to i64
    store i64 %z, ptr %po, align 8
    %next = add i64 %i, 1
    br label %test
exit:
    ret i64 %c
}
