from context27 import *
def unroll(src):
    if '.Lword:' in src:
        return src.replace('.Lword:', '''    cmp rsi,4
    jb .Lword
.Lgroup:
'''+''.join(f'''    mov r9,[rdi+r8*8+{i*8}]
    test r9b,1
    jz .Lskip{i}
    mov [rcx+rax*8],r9
    add rdx,r9
    inc rax
.Lskip{i}:
''' for i in range(4))+'''    add r8,4
    mov r10,rsi
    sub r10,r8
    cmp r10,4
    jae .Lgroup
    test r10,r10
    je .Ldone
.Lword:''')
    return src.replace('.Lscan:', '''.Lscan:
    mov r10d,r11d
    sub r10d,esi
    cmp r10d,4
    jb .Ltail
.Lgroup:
    popcnt rax,[rdi+rsi*8]
    add r9d,eax
    popcnt rax,[rdi+rsi*8+8]
    add r9d,eax
    popcnt rax,[rdi+rsi*8+16]
    add r9d,eax
    popcnt rax,[rdi+rsi*8+24]
    add r9d,eax
    add esi,4
    sub r10d,4
    cmp r10d,4
    jae .Lgroup
.Ltail:''')
def compact(arm,src,discover):
    if arm=='H':
        if discover:
            src=src.replace('    for i in 0..n {','''    if n>=16 {
        let mix = (0..16).map(|i| (*x.add(i)&1) as usize).sum::<usize>();
        if (3..=13).contains(&mix) {
            for i in 0..n {
                let v=*x.add(i);
                *out.add(count)=v;
                count+=(v&1) as usize;
                sum=sum.wrapping_add(v & (v&1).wrapping_neg());
            }
            return Result {count,sum}
        }
    }
    for i in 0..n {''')
        else:
            src=src[:src.index('        if word')]+'''        *out.add(count)=word;
        count+=(word&1) as usize;
        sum=sum.wrapping_add(word & (word&1).wrapping_neg());
    }
    Result { count, sum }
}
'''
        return src
    if arm=='A':
        body='''.Lflat:
    mov r9,[rdi+r8*8]
    mov [rcx+rax*8],r9
    mov r10,r9
    and r10d,1
    add rax,r10
    neg r10
    and r9,r10
    add rdx,r9
    inc r8
    cmp r8,rsi
    jb .Lflat
    ret
'''
        if discover:
            return src.replace('.Lword:', '''    cmp rsi,16
    jb .Lword
    xor r11d,r11d
.Lsample:
    mov r9d,[rdi+r8*8]
    and r9d,1
    add r11d,r9d
    inc r8
    cmp r8,16
    jb .Lsample
    xor r8d,r8d
    sub r11d,3
    cmp r11d,10
    ja .Lword
'''+body+'.Lword:')
        return src[:src.index('.Lword:')]+body+src[src.index('.Ldone:'):]
    flat=src[:src.index('  br i1 %odd')]+'''  %d = getelementptr i64, ptr %out, i64 %k
  store i64 %v, ptr %d, align 8
  %keep = zext i1 %odd to i64
  %count = add i64 %k, %keep
  %addend = select i1 %odd, i64 %v, i64 0
  %sum = add i64 %s, %addend
  br label %next
next:
'''+src[src.index('  %nexti ='):]
    if not discover:return flat
    return flat.replace('@work','@flat')+src.replace('@work','@branch')+'''
define {i64,i64} @work(ptr %x,i64 %n,ptr %out) {
  %small = icmp ult i64 %n, 16
  br i1 %small, label %b, label %sample
sample:
  %i = phi i64 [0,%0],[%ii,%sample]
  %s = phi i64 [0,%0],[%ss,%sample]
  %a = getelementptr i64, ptr %x,i64 %i
  %v = load i64,ptr %a
  %o = and i64 %v,1
  %ss = add i64 %s,%o
  %ii = add i64 %i,1
  %more = icmp ult i64 %ii,16
  br i1 %more, label %sample,label %choose
choose:
  %d=sub i64 %ss,3
  %mixed=icmp ult i64 %d,11
  br i1 %mixed,label %f,label %b
f:
  %flat=call {i64,i64} @flat(ptr %x,i64 %n,ptr %out)
  ret {i64,i64} %flat
b:
  %r=call {i64,i64} @branch(ptr %x,i64 %n,ptr %out)
  ret {i64,i64} %r
}
'''
def bitmap(arm,src,discover):
    if arm=='H':
        if discover:
            return src.replace('x: *const u64, lo','x: *const u64, p: *mut u32, lo').replace('let (mut i,','let (i,').replace('''    let mut result = 0u32;
    while i < end {
        result = result.wrapping_add((*x.add(i)).count_ones());
        i += 1;
    }''','''    let mut result = *p.add(end)-*p.add(i);''').replace('    for j in 0..m {','''    *_scratch=0;
    for i in 0.._n { *_scratch.add(i+1)=*_scratch.add(i)+(*x.add(i)).count_ones(); }
    for j in 0..m {''').replace('= count(x,','= count(x, _scratch,')
        return src.replace('    while i < end {','''    while i+4 <= end {
        for j in 0..4 { result+=(*x.add(i+j)).count_ones(); }
        i+=4;
    }
    while i < end {''')
    if arm=='A':
        if not discover:return unroll(src)
        return (src[:src.index('.Lscan:')]+'''.Lscan:
    add r9d,[rbx+r11*4]
    sub r9d,[rbx+rsi*4]
'''+src[src.index('.Lemit:'):]).replace('.Lquery:', '''    push rbx
    mov rbx,r9
    xor eax,eax
    xor r9d,r9d
    mov [rbx],eax
    test rsi,rsi
    je .Lquery
.Lbuild:
    popcnt r10,[rdi+rax*8]
    add r9d,r10d
    inc rax
    mov [rbx+rax*4],r9d
    cmp rax,rsi
    jb .Lbuild
.Lquery:''').replace('.Ldone:', '    pop rbx\n.Ldone:')
    if not discover:return src.replace('label %scan\nemit:', 'label %scan, !llvm.loop !0\nemit:')+'\n!0 = distinct !{!0,!1}\n!1 = !{!"llvm.loop.unroll.count", i32 4}\n'
    return (src[:src.index('  br label %scan')]+'''  %pe=getelementptr i32,ptr %scratch,i32 %end
  %ps=getelementptr i32,ptr %scratch,i32 %first
  %e=load i32,ptr %pe
  %st=load i32,ptr %ps
  %v=sub i32 %e,%st
  %s=add i32 %v,%diff
  br label %emit
'''+src[src.index('emit:\n'):]).replace('  %none =','''  store i32 0,ptr %scratch
  br label %prep
prep:
  %z=phi i64 [0,%entry],[%zz,%build]
  %c=phi i32 [0,%entry],[%cc,%build]
  %has=icmp ult i64 %z,%n
  br i1 %has,label %build,label %init
build:
  %ad=getelementptr i64,ptr %x,i64 %z
  %w=load i64,ptr %ad
  %pc=call i64 @llvm.ctpop.i64(i64 %w)
  %pc32=trunc i64 %pc to i32
  %cc=add i32 %c,%pc32
  %zz=add i64 %z,1
  %pd=getelementptr i32,ptr %scratch,i64 %zz
  store i32 %cc,ptr %pd
  br label %prep
init:
  %none =''').replace('phi i64 [0, %entry]', 'phi i64 [0, %init]')
def pilot():
    start=time.time()
    rows=[]
    for t,a in itertools.product(['compact','bitmap'],'HAM'):
        src=(ROOT/t/('start.'+EXT[a])).read_text()
        for kind in ['base','local','discover']+(['unroll'] if (a,t)==('A','compact') else []):
            s=src if kind=='base' else unroll(src) if kind=='unroll' else (bitmap if t=='bitmap' else compact)(a,src,kind=='discover')
            d=WORK/f'{t}{a}{kind}'
            prep(d,t,a,13,s)
            rec=dict(task=t,arm=a,kind=kind,src=s)
            t0=time.monotonic()
            try:
                rec.update(build(d,a))
                rec['build']=time.monotonic()-t0
                rec['graph']=graph(d)
                if a=='A' and t=='compact':rec['check']=check27.check(d/'kernel.o',ROOT/t/'interface.json')
                validate(d,13)
                rec['rows']=sample(d,13,9)
                rec['ns']=times(rec['rows'])
                rec['score']=statistics.geometric_mean(rec['ns'])
            except Exception as e:rec['error']=str(e)
            print(t,a,kind,rec.get('check',{}).get('result'),rec.get('error',rec.get('score')),flush=True)
            rows.append(rec)
    write(DATA/'pilot.json.gz',dict(start=start,wall=time.time()-start,rows=rows))
if __name__=='__main__':pilot()
