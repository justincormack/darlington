; Adjacent bit changes. Each vector covers four edges of the input.
target triple = "x86_64-unknown-linux-gnu"

declare i64 @llvm.ctpop.i64(i64)
declare i64 @llvm.vector.reduce.add.v4i64(<4 x i64>)
declare <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8>, <32 x i8>)
declare <4 x i64> @llvm.x86.avx2.psad.bw(<32 x i8>, <32 x i8>)

define i64 @worker(ptr nocapture readonly %x, i64 %n) #0 {
entry:
  %empty = icmp ult i64 %n, 2
  br i1 %empty, label %zero, label %setup

zero:
  ret i64 0

setup:
  %edges = sub nuw i64 %n, 1
  %short = icmp ult i64 %edges, 12
  br i1 %short, label %scalar.start, label %vectors

vectors:
  %end4 = and i64 %edges, -4
  %end64 = and i64 %edges, -64
  %large = icmp ne i64 %end64, 0
  br i1 %large, label %bulk, label %remainder

; Count 16 difference vectors with a carry-save tree. Only carries of
; weight 16 need a population count inside the loop.
bulk:
  %i = phi i64 [ 0, %vectors ], [ %next, %bulk ]
  %acc = phi <4 x i64> [ zeroinitializer, %vectors ], [ %acc.next, %bulk ]
  %ones = phi <4 x i64> [ zeroinitializer, %vectors ], [ %ones.8, %bulk ]
  %twos = phi <4 x i64> [ zeroinitializer, %vectors ], [ %twos.4, %bulk ]
  %fours = phi <4 x i64> [ zeroinitializer, %vectors ], [ %fours.2, %bulk ]
  %eights = phi <4 x i64> [ zeroinitializer, %vectors ], [ %eights.1, %bulk ]
  %base = getelementptr inbounds i64, ptr %x, i64 %i
  %a.ptr.0 = getelementptr inbounds i64, ptr %base, i64 0
  %b.ptr.0 = getelementptr inbounds i64, ptr %base, i64 1
  %a.0 = load <4 x i64>, ptr %a.ptr.0, align 8
  %b.0 = load <4 x i64>, ptr %b.ptr.0, align 8
  %diff.0 = xor <4 x i64> %a.0, %b.0
  %a.ptr.1 = getelementptr inbounds i64, ptr %base, i64 4
  %b.ptr.1 = getelementptr inbounds i64, ptr %base, i64 5
  %a.1 = load <4 x i64>, ptr %a.ptr.1, align 8
  %b.1 = load <4 x i64>, ptr %b.ptr.1, align 8
  %diff.1 = xor <4 x i64> %a.1, %b.1
  %xor.ones.1 = xor <4 x i64> %diff.0, %diff.1
  %both.ones.1 = and <4 x i64> %diff.0, %diff.1
  %pass.ones.1 = and <4 x i64> %xor.ones.1, %ones
  %carry.ones.1 = or <4 x i64> %both.ones.1, %pass.ones.1
  %ones.1 = xor <4 x i64> %xor.ones.1, %ones

  %a.ptr.2 = getelementptr inbounds i64, ptr %base, i64 8
  %b.ptr.2 = getelementptr inbounds i64, ptr %base, i64 9
  %a.2 = load <4 x i64>, ptr %a.ptr.2, align 8
  %b.2 = load <4 x i64>, ptr %b.ptr.2, align 8
  %diff.2 = xor <4 x i64> %a.2, %b.2
  %a.ptr.3 = getelementptr inbounds i64, ptr %base, i64 12
  %b.ptr.3 = getelementptr inbounds i64, ptr %base, i64 13
  %a.3 = load <4 x i64>, ptr %a.ptr.3, align 8
  %b.3 = load <4 x i64>, ptr %b.ptr.3, align 8
  %diff.3 = xor <4 x i64> %a.3, %b.3
  %xor.ones.2 = xor <4 x i64> %diff.2, %diff.3
  %both.ones.2 = and <4 x i64> %diff.2, %diff.3
  %pass.ones.2 = and <4 x i64> %xor.ones.2, %ones.1
  %carry.ones.2 = or <4 x i64> %both.ones.2, %pass.ones.2
  %ones.2 = xor <4 x i64> %xor.ones.2, %ones.1

  %xor.twos.1 = xor <4 x i64> %carry.ones.1, %carry.ones.2
  %both.twos.1 = and <4 x i64> %carry.ones.1, %carry.ones.2
  %pass.twos.1 = and <4 x i64> %xor.twos.1, %twos
  %carry.twos.1 = or <4 x i64> %both.twos.1, %pass.twos.1
  %twos.1 = xor <4 x i64> %xor.twos.1, %twos

  %a.ptr.4 = getelementptr inbounds i64, ptr %base, i64 16
  %b.ptr.4 = getelementptr inbounds i64, ptr %base, i64 17
  %a.4 = load <4 x i64>, ptr %a.ptr.4, align 8
  %b.4 = load <4 x i64>, ptr %b.ptr.4, align 8
  %diff.4 = xor <4 x i64> %a.4, %b.4
  %a.ptr.5 = getelementptr inbounds i64, ptr %base, i64 20
  %b.ptr.5 = getelementptr inbounds i64, ptr %base, i64 21
  %a.5 = load <4 x i64>, ptr %a.ptr.5, align 8
  %b.5 = load <4 x i64>, ptr %b.ptr.5, align 8
  %diff.5 = xor <4 x i64> %a.5, %b.5
  %xor.ones.3 = xor <4 x i64> %diff.4, %diff.5
  %both.ones.3 = and <4 x i64> %diff.4, %diff.5
  %pass.ones.3 = and <4 x i64> %xor.ones.3, %ones.2
  %carry.ones.3 = or <4 x i64> %both.ones.3, %pass.ones.3
  %ones.3 = xor <4 x i64> %xor.ones.3, %ones.2

  %a.ptr.6 = getelementptr inbounds i64, ptr %base, i64 24
  %b.ptr.6 = getelementptr inbounds i64, ptr %base, i64 25
  %a.6 = load <4 x i64>, ptr %a.ptr.6, align 8
  %b.6 = load <4 x i64>, ptr %b.ptr.6, align 8
  %diff.6 = xor <4 x i64> %a.6, %b.6
  %a.ptr.7 = getelementptr inbounds i64, ptr %base, i64 28
  %b.ptr.7 = getelementptr inbounds i64, ptr %base, i64 29
  %a.7 = load <4 x i64>, ptr %a.ptr.7, align 8
  %b.7 = load <4 x i64>, ptr %b.ptr.7, align 8
  %diff.7 = xor <4 x i64> %a.7, %b.7
  %xor.ones.4 = xor <4 x i64> %diff.6, %diff.7
  %both.ones.4 = and <4 x i64> %diff.6, %diff.7
  %pass.ones.4 = and <4 x i64> %xor.ones.4, %ones.3
  %carry.ones.4 = or <4 x i64> %both.ones.4, %pass.ones.4
  %ones.4 = xor <4 x i64> %xor.ones.4, %ones.3

  %xor.twos.2 = xor <4 x i64> %carry.ones.3, %carry.ones.4
  %both.twos.2 = and <4 x i64> %carry.ones.3, %carry.ones.4
  %pass.twos.2 = and <4 x i64> %xor.twos.2, %twos.1
  %carry.twos.2 = or <4 x i64> %both.twos.2, %pass.twos.2
  %twos.2 = xor <4 x i64> %xor.twos.2, %twos.1

  %xor.fours.1 = xor <4 x i64> %carry.twos.1, %carry.twos.2
  %both.fours.1 = and <4 x i64> %carry.twos.1, %carry.twos.2
  %pass.fours.1 = and <4 x i64> %xor.fours.1, %fours
  %carry.fours.1 = or <4 x i64> %both.fours.1, %pass.fours.1
  %fours.1 = xor <4 x i64> %xor.fours.1, %fours

  %a.ptr.8 = getelementptr inbounds i64, ptr %base, i64 32
  %b.ptr.8 = getelementptr inbounds i64, ptr %base, i64 33
  %a.8 = load <4 x i64>, ptr %a.ptr.8, align 8
  %b.8 = load <4 x i64>, ptr %b.ptr.8, align 8
  %diff.8 = xor <4 x i64> %a.8, %b.8
  %a.ptr.9 = getelementptr inbounds i64, ptr %base, i64 36
  %b.ptr.9 = getelementptr inbounds i64, ptr %base, i64 37
  %a.9 = load <4 x i64>, ptr %a.ptr.9, align 8
  %b.9 = load <4 x i64>, ptr %b.ptr.9, align 8
  %diff.9 = xor <4 x i64> %a.9, %b.9
  %xor.ones.5 = xor <4 x i64> %diff.8, %diff.9
  %both.ones.5 = and <4 x i64> %diff.8, %diff.9
  %pass.ones.5 = and <4 x i64> %xor.ones.5, %ones.4
  %carry.ones.5 = or <4 x i64> %both.ones.5, %pass.ones.5
  %ones.5 = xor <4 x i64> %xor.ones.5, %ones.4

  %a.ptr.10 = getelementptr inbounds i64, ptr %base, i64 40
  %b.ptr.10 = getelementptr inbounds i64, ptr %base, i64 41
  %a.10 = load <4 x i64>, ptr %a.ptr.10, align 8
  %b.10 = load <4 x i64>, ptr %b.ptr.10, align 8
  %diff.10 = xor <4 x i64> %a.10, %b.10
  %a.ptr.11 = getelementptr inbounds i64, ptr %base, i64 44
  %b.ptr.11 = getelementptr inbounds i64, ptr %base, i64 45
  %a.11 = load <4 x i64>, ptr %a.ptr.11, align 8
  %b.11 = load <4 x i64>, ptr %b.ptr.11, align 8
  %diff.11 = xor <4 x i64> %a.11, %b.11
  %xor.ones.6 = xor <4 x i64> %diff.10, %diff.11
  %both.ones.6 = and <4 x i64> %diff.10, %diff.11
  %pass.ones.6 = and <4 x i64> %xor.ones.6, %ones.5
  %carry.ones.6 = or <4 x i64> %both.ones.6, %pass.ones.6
  %ones.6 = xor <4 x i64> %xor.ones.6, %ones.5

  %xor.twos.3 = xor <4 x i64> %carry.ones.5, %carry.ones.6
  %both.twos.3 = and <4 x i64> %carry.ones.5, %carry.ones.6
  %pass.twos.3 = and <4 x i64> %xor.twos.3, %twos.2
  %carry.twos.3 = or <4 x i64> %both.twos.3, %pass.twos.3
  %twos.3 = xor <4 x i64> %xor.twos.3, %twos.2

  %a.ptr.12 = getelementptr inbounds i64, ptr %base, i64 48
  %b.ptr.12 = getelementptr inbounds i64, ptr %base, i64 49
  %a.12 = load <4 x i64>, ptr %a.ptr.12, align 8
  %b.12 = load <4 x i64>, ptr %b.ptr.12, align 8
  %diff.12 = xor <4 x i64> %a.12, %b.12
  %a.ptr.13 = getelementptr inbounds i64, ptr %base, i64 52
  %b.ptr.13 = getelementptr inbounds i64, ptr %base, i64 53
  %a.13 = load <4 x i64>, ptr %a.ptr.13, align 8
  %b.13 = load <4 x i64>, ptr %b.ptr.13, align 8
  %diff.13 = xor <4 x i64> %a.13, %b.13
  %xor.ones.7 = xor <4 x i64> %diff.12, %diff.13
  %both.ones.7 = and <4 x i64> %diff.12, %diff.13
  %pass.ones.7 = and <4 x i64> %xor.ones.7, %ones.6
  %carry.ones.7 = or <4 x i64> %both.ones.7, %pass.ones.7
  %ones.7 = xor <4 x i64> %xor.ones.7, %ones.6

  %a.ptr.14 = getelementptr inbounds i64, ptr %base, i64 56
  %b.ptr.14 = getelementptr inbounds i64, ptr %base, i64 57
  %a.14 = load <4 x i64>, ptr %a.ptr.14, align 8
  %b.14 = load <4 x i64>, ptr %b.ptr.14, align 8
  %diff.14 = xor <4 x i64> %a.14, %b.14
  %a.ptr.15 = getelementptr inbounds i64, ptr %base, i64 60
  %b.ptr.15 = getelementptr inbounds i64, ptr %base, i64 61
  %a.15 = load <4 x i64>, ptr %a.ptr.15, align 8
  %b.15 = load <4 x i64>, ptr %b.ptr.15, align 8
  %diff.15 = xor <4 x i64> %a.15, %b.15
  %xor.ones.8 = xor <4 x i64> %diff.14, %diff.15
  %both.ones.8 = and <4 x i64> %diff.14, %diff.15
  %pass.ones.8 = and <4 x i64> %xor.ones.8, %ones.7
  %carry.ones.8 = or <4 x i64> %both.ones.8, %pass.ones.8
  %ones.8 = xor <4 x i64> %xor.ones.8, %ones.7

  %xor.twos.4 = xor <4 x i64> %carry.ones.7, %carry.ones.8
  %both.twos.4 = and <4 x i64> %carry.ones.7, %carry.ones.8
  %pass.twos.4 = and <4 x i64> %xor.twos.4, %twos.3
  %carry.twos.4 = or <4 x i64> %both.twos.4, %pass.twos.4
  %twos.4 = xor <4 x i64> %xor.twos.4, %twos.3

  %xor.fours.2 = xor <4 x i64> %carry.twos.3, %carry.twos.4
  %both.fours.2 = and <4 x i64> %carry.twos.3, %carry.twos.4
  %pass.fours.2 = and <4 x i64> %xor.fours.2, %fours.1
  %carry.fours.2 = or <4 x i64> %both.fours.2, %pass.fours.2
  %fours.2 = xor <4 x i64> %xor.fours.2, %fours.1

  %xor.eights.1 = xor <4 x i64> %carry.fours.1, %carry.fours.2
  %both.eights.1 = and <4 x i64> %carry.fours.1, %carry.fours.2
  %pass.eights.1 = and <4 x i64> %xor.eights.1, %eights
  %carry.eights.1 = or <4 x i64> %both.eights.1, %pass.eights.1
  %eights.1 = xor <4 x i64> %xor.eights.1, %eights

  %lo.sixteen = and <4 x i64> %carry.eights.1, <i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095>
  %shr.sixteen = lshr <4 x i64> %carry.eights.1, <i64 4, i64 4, i64 4, i64 4>
  %hi.sixteen = and <4 x i64> %shr.sixteen, <i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095>
  %low.sixteen = bitcast <4 x i64> %lo.sixteen to <32 x i8>
  %high.sixteen = bitcast <4 x i64> %hi.sixteen to <32 x i8>
  %lc.sixteen = call <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8> <i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4, i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4>, <32 x i8> %low.sixteen)
  %hc.sixteen = call <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8> <i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4, i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4>, <32 x i8> %high.sixteen)
  %pc.sixteen = add <32 x i8> %lc.sixteen, %hc.sixteen
  %sums = call <4 x i64> @llvm.x86.avx2.psad.bw(<32 x i8> %pc.sixteen, <32 x i8> zeroinitializer)
  %acc.next = add <4 x i64> %acc, %sums
  %next = add nuw i64 %i, 64
  %done = icmp eq i64 %next, %end64
  br i1 %done, label %digits, label %bulk, !llvm.loop !0

; Each byte of a counted digit is at most 8. The weighted sum fits
; in 120, leaving room for up to 15 more vectors before reduction.
digits:
  %weighted = shl <4 x i64> %acc.next, <i64 4, i64 4, i64 4, i64 4>
  %lo.one = and <4 x i64> %ones.8, <i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095>
  %shr.one = lshr <4 x i64> %ones.8, <i64 4, i64 4, i64 4, i64 4>
  %hi.one = and <4 x i64> %shr.one, <i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095>
  %low.one = bitcast <4 x i64> %lo.one to <32 x i8>
  %high.one = bitcast <4 x i64> %hi.one to <32 x i8>
  %lc.one = call <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8> <i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4, i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4>, <32 x i8> %low.one)
  %hc.one = call <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8> <i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4, i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4>, <32 x i8> %high.one)
  %pc.one = add <32 x i8> %lc.one, %hc.one
  %lo.two = and <4 x i64> %twos.4, <i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095>
  %shr.two = lshr <4 x i64> %twos.4, <i64 4, i64 4, i64 4, i64 4>
  %hi.two = and <4 x i64> %shr.two, <i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095>
  %low.two = bitcast <4 x i64> %lo.two to <32 x i8>
  %high.two = bitcast <4 x i64> %hi.two to <32 x i8>
  %lc.two = call <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8> <i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4, i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4>, <32 x i8> %low.two)
  %hc.two = call <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8> <i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4, i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4>, <32 x i8> %high.two)
  %pc.two = add <32 x i8> %lc.two, %hc.two
  %raw.two = bitcast <32 x i8> %pc.two to <4 x i64>
  %scaled.two = shl <4 x i64> %raw.two, <i64 1, i64 1, i64 1, i64 1>
  %bytes.two = bitcast <4 x i64> %scaled.two to <32 x i8>
  %lo.four = and <4 x i64> %fours.2, <i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095>
  %shr.four = lshr <4 x i64> %fours.2, <i64 4, i64 4, i64 4, i64 4>
  %hi.four = and <4 x i64> %shr.four, <i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095>
  %low.four = bitcast <4 x i64> %lo.four to <32 x i8>
  %high.four = bitcast <4 x i64> %hi.four to <32 x i8>
  %lc.four = call <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8> <i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4, i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4>, <32 x i8> %low.four)
  %hc.four = call <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8> <i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4, i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4>, <32 x i8> %high.four)
  %pc.four = add <32 x i8> %lc.four, %hc.four
  %raw.four = bitcast <32 x i8> %pc.four to <4 x i64>
  %scaled.four = shl <4 x i64> %raw.four, <i64 2, i64 2, i64 2, i64 2>
  %bytes.four = bitcast <4 x i64> %scaled.four to <32 x i8>
  %lo.eight = and <4 x i64> %eights.1, <i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095>
  %shr.eight = lshr <4 x i64> %eights.1, <i64 4, i64 4, i64 4, i64 4>
  %hi.eight = and <4 x i64> %shr.eight, <i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095>
  %low.eight = bitcast <4 x i64> %lo.eight to <32 x i8>
  %high.eight = bitcast <4 x i64> %hi.eight to <32 x i8>
  %lc.eight = call <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8> <i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4, i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4>, <32 x i8> %low.eight)
  %hc.eight = call <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8> <i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4, i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4>, <32 x i8> %high.eight)
  %pc.eight = add <32 x i8> %lc.eight, %hc.eight
  %raw.eight = bitcast <32 x i8> %pc.eight to <4 x i64>
  %scaled.eight = shl <4 x i64> %raw.eight, <i64 3, i64 3, i64 3, i64 3>
  %bytes.eight = bitcast <4 x i64> %scaled.eight to <32 x i8>
  %small = add <32 x i8> %pc.one, %bytes.two
  %big = add <32 x i8> %bytes.four, %bytes.eight
  %residual = add <32 x i8> %small, %big
  br label %remainder

remainder:
  %groups = phi <4 x i64> [ zeroinitializer, %vectors ], [ %weighted, %digits ]
  %initial = phi <32 x i8> [ zeroinitializer, %vectors ], [ %residual, %digits ]
  %finished = icmp eq i64 %end64, %end4
  br i1 %finished, label %reduce, label %tail

tail:
  %j = phi i64 [ %end64, %remainder ], [ %j.next, %tail ]
  %subtotal = phi <32 x i8> [ %initial, %remainder ], [ %subtotal.next, %tail ]
  %tail.base = getelementptr inbounds i64, ptr %x, i64 %j
  %a.ptr.tail = getelementptr inbounds i64, ptr %tail.base, i64 0
  %b.ptr.tail = getelementptr inbounds i64, ptr %tail.base, i64 1
  %a.tail = load <4 x i64>, ptr %a.ptr.tail, align 8
  %b.tail = load <4 x i64>, ptr %b.ptr.tail, align 8
  %diff.tail = xor <4 x i64> %a.tail, %b.tail
  %lo.tail = and <4 x i64> %diff.tail, <i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095>
  %shr.tail = lshr <4 x i64> %diff.tail, <i64 4, i64 4, i64 4, i64 4>
  %hi.tail = and <4 x i64> %shr.tail, <i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095, i64 1085102592571150095>
  %low.tail = bitcast <4 x i64> %lo.tail to <32 x i8>
  %high.tail = bitcast <4 x i64> %hi.tail to <32 x i8>
  %lc.tail = call <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8> <i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4, i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4>, <32 x i8> %low.tail)
  %hc.tail = call <32 x i8> @llvm.x86.avx2.pshuf.b(<32 x i8> <i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4, i8 0, i8 1, i8 1, i8 2, i8 1, i8 2, i8 2, i8 3, i8 1, i8 2, i8 2, i8 3, i8 2, i8 3, i8 3, i8 4>, <32 x i8> %high.tail)
  %pc.tail = add <32 x i8> %lc.tail, %hc.tail
  %subtotal.next = add <32 x i8> %subtotal, %pc.tail
  %j.next = add nuw i64 %j, 4
  %tail.done = icmp eq i64 %j.next, %end4
  br i1 %tail.done, label %reduce, label %tail, !llvm.loop !3

reduce:
  %bytes = phi <32 x i8> [ %initial, %remainder ], [ %subtotal.next, %tail ]
  %partial = call <4 x i64> @llvm.x86.avx2.psad.bw(<32 x i8> %bytes, <32 x i8> zeroinitializer)
  %totals = add <4 x i64> %groups, %partial
  %vector.sum = call i64 @llvm.vector.reduce.add.v4i64(<4 x i64> %totals)
  %exact = icmp eq i64 %edges, %end4
  br i1 %exact, label %return, label %scalar.start

; Short inputs and the final one to three edges.
scalar.start:
  %start = phi i64 [ 0, %setup ], [ %end4, %reduce ]
  %seed = phi i64 [ 0, %setup ], [ %vector.sum, %reduce ]
  %first.ptr = getelementptr inbounds i64, ptr %x, i64 %start
  %first = load i64, ptr %first.ptr, align 8
  br label %scalar

scalar:
  %k = phi i64 [ %start, %scalar.start ], [ %k.next, %scalar ]
  %prev = phi i64 [ %first, %scalar.start ], [ %current, %scalar ]
  %sum = phi i64 [ %seed, %scalar.start ], [ %sum.next, %scalar ]
  %k.next = add nuw i64 %k, 1
  %ptr = getelementptr inbounds i64, ptr %x, i64 %k.next
  %current = load i64, ptr %ptr, align 8
  %diff = xor i64 %prev, %current
  %bits = call i64 @llvm.ctpop.i64(i64 %diff)
  %sum.next = add nuw i64 %sum, %bits
  %last = icmp eq i64 %k.next, %edges
  br i1 %last, label %return, label %scalar, !llvm.loop !4

return:
  %result = phi i64 [ %vector.sum, %reduce ], [ %sum.next, %scalar ]
  ret i64 %result
}

attributes #0 = { nofree norecurse nosync nounwind willreturn memory(argmem: read) "target-cpu"="x86-64-v3" "target-features"="+avx,+avx2,+popcnt" "prefer-vector-width"="256" }

!0 = distinct !{!0, !1, !2}
!1 = !{!"llvm.loop.unroll.disable"}
!2 = !{!"llvm.loop.vectorize.enable", i1 false}
!3 = distinct !{!3, !1, !2}
!4 = distinct !{!4, !1, !2}
