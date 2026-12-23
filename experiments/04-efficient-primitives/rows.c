#include <lean/lean.h>
extern int printf(const char *, ...);
extern int posix_memalign(void **,size_t,size_t);
extern void free(void *);
struct timespec { long sec, nsec; };
extern int clock_gettime(int,struct timespec *);
typedef uint64_t U;
extern U general(const uint8_t *, size_t);
extern U aligned(const uint8_t *, size_t);

static U now(void) {
    struct timespec t;
    clock_gettime(1,&t);
    return t.sec*1000000000ULL+t.nsec;
}

// Different translation unit from the reduction so reuse performs real loads.
#define REPEAT(name,fn) __attribute__((noinline)) U name(const uint8_t *p,size_t n,int uses) { \
    U h=0; for (int i=0;i<uses;i++) h+=fn(p,n); return h; }
REPEAT(unknown,general)
REPEAT(known,aligned)
__attribute__((noinline)) U checked(const uint8_t *p,size_t n,int uses) {
    return ((uintptr_t)p%16) ? unknown(p,n,uses) : known(p,n,uses);
}

enum layout { DIRECT, TIGHT, PAD, OFF8, OFF1 };
enum path { GENERAL, CHECK, GUARANTEED };
struct job { int layout,path,uses; };
static void bench(const uint8_t *src,size_t n,U expected,struct job j,int round) {
    const char *layouts[]={"lean","tight","pad","off8","off1"};
    const char *paths[]={"general","checked","known"};
    int batches = n>100 ? 6 : 256;
    size_t row = 8*n, offset = j.layout==OFF8 ? 8 : j.layout==OFF1 ? 1 : 0;
    size_t stride = j.layout>=PAD ? (row+15)&~(size_t)15 : row;
    size_t bytes = offset+4*stride;
    U build=0,loop=0,total=0,seen=0;
    for (int b=0;b<batches;b++) {
        U t0=now();
        void *allocation = 0;
        const uint8_t *base=src;
        if (j.layout!=DIRECT) {
            if (posix_memalign(&allocation,16,bytes)) __builtin_trap();
            uint8_t *dest = (uint8_t *)allocation + offset;
            for (int k=0;k<4;k++) __builtin_memcpy(dest+k*stride,src+k*row,row);
            base=dest;
        }
        U t1=now(),h=0;
        for (int k=0;k<4;k++) {
            const uint8_t *p=base+k*stride;
            switch (j.path) {
            case GENERAL: h+=unknown(p,n,j.uses); break;
            case CHECK: h+=checked(p,n,j.uses); break;
            case GUARANTEED: h+=known(p,n,j.uses); break;
            }
        }
        U t2=now();
        if (allocation) free(allocation);
        U t3=now();
        if (h!=expected*j.uses) __builtin_trap();
        seen+=h;
        build+=t1-t0; loop+=t2-t1; total+=t3-t0;
    }
    size_t mod = j.layout==DIRECT ? (uintptr_t)src%16 : offset;
    int hits=0;
    for (int k=0;k<4;k++) hits+=((mod+k*stride)%16==0);
    printf("%d,%zu,%s,%s,%d,%zu,%zu,%d,%d,%llu,%llu,%llu,%llu\n",round,n,
        layouts[j.layout],paths[j.path],j.uses,bytes-4*row,mod,hits,batches,
        (unsigned long long)build,(unsigned long long)loop,(unsigned long long)total,
        (unsigned long long)seen);
}

lean_object *measure_rows(lean_object *xs,size_t n,U expected) {
    if (n==0 || n>(SIZE_MAX-128)/32 || lean_sarray_size(xs)!=32*n) __builtin_trap();
    const uint8_t *src=lean_sarray_cptr(xs);
    struct job jobs[22];
    int count=0;
    for (int uses=1;uses<=8;uses*=8) for (int l=DIRECT;l<=OFF1;l++) {
        jobs[count++]=(struct job){l,GENERAL,uses};
        jobs[count++]=(struct job){l,CHECK,uses};
        if (l==PAD) jobs[count++]=(struct job){l,GUARANTEED,uses};
    }
    U state=43;
    for (int r=0;r<14;r++) for (int i=count;i>0;i--) {
        state=state*6364136223846793005ULL+1442695040888963407ULL;
        int j=(state>>32)%i;
        struct job x=jobs[j]; jobs[j]=jobs[i-1]; jobs[i-1]=x;
        bench(src,n,expected,x,r);
    }
    return lean_io_result_mk_ok(lean_box(0));
}
