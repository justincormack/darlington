target triple = "x86_64-unknown-linux-gnu"

declare i64 @llvm.ctpop.i64(i64)

define i64 @worker(ptr %x, i64 %n) nounwind "target-cpu"="x86-64-v3" "target-features"="+popcnt" {
entry:
  %short = icmp ult i64 %n, 2
  br i1 %short, label %zero, label %setup

zero:
  ret i64 0

setup:
  %m = sub nuw i64 %n, 1
  %pairs = lshr i64 %m, 1
  %odd = trunc i64 %m to i1
  %single = icmp eq i64 %pairs, 0
  br i1 %single, label %check, label %body

body:
  %p = phi ptr [ %x, %setup ], [ %next, %body ]
  %left = phi i64 [ %pairs, %setup ], [ %remaining, %body ]
  %acc = phi i64 [ 0, %setup ], [ %updated, %body ]
  %mid = getelementptr inbounds i64, ptr %p, i64 1
  %next = getelementptr inbounds i64, ptr %p, i64 2
  %a = load volatile i64, ptr %p, align 8
  %b = load i64, ptr %mid, align 8
  %c = load i64, ptr %next, align 8
  %ab = xor i64 %a, %b
  %bc = xor i64 %b, %c
  %u = call i64 @llvm.ctpop.i64(i64 %ab)
  %v = call i64 @llvm.ctpop.i64(i64 %bc)
  %delta = add nuw i64 %u, %v
  %updated = add nuw i64 %acc, %delta
  %remaining = sub nuw i64 %left, 1
  %more = icmp ne i64 %remaining, 0
  br i1 %more, label %body, label %check, !llvm.loop !0

check:
  %q = phi ptr [ %x, %setup ], [ %next, %body ]
  %total = phi i64 [ 0, %setup ], [ %updated, %body ]
  br i1 %odd, label %tail, label %done

tail:
  %last = getelementptr inbounds i64, ptr %q, i64 1
  %s = load volatile i64, ptr %q, align 8
  %t = load i64, ptr %last, align 8
  %st = xor i64 %s, %t
  %bits = call i64 @llvm.ctpop.i64(i64 %st)
  %result = add nuw i64 %total, %bits
  ret i64 %result

done:
  ret i64 %total
}

!0 = distinct !{!0, !1}
!1 = !{!"llvm.loop.unroll.disable"}
