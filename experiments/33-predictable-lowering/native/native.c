// Independent caller. Guard layout and timing protocol adapted from E27 and E31.
#define _GNU_SOURCE
#include <assert.h>
#include <dlfcn.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <time.h>
#include <unistd.h>

typedef uint64_t U;
typedef uint32_t W;
typedef struct { U count, sum; } Pair;
typedef union {
    void *addr;
    void (*scan)(const U*, U, const W*, U, W*, W*);
    Pair (*compact)(const U*, U, U*);
    U (*transition)(const U*, U);
} Worker;
extern int probe(void*, const U*, void*, Pair*);
static char task;
static Worker load(const char *path) {
    void *h = dlopen(path, RTLD_LOCAL | RTLD_NOW);
    if (!h) { fprintf(stderr, "%s\n", dlerror()); exit(2); }
    Worker w = { .addr = dlsym(h, "work") };
    assert(w.addr);
    return w;
}
static U state;
static U random64(void) {
    U x = (state += UINT64_C(0x9e3779b97f4a7c15));
    x = (x ^ (x >> 30)) * UINT64_C(0xbf58476d1ce4e5b9);
    x = (x ^ (x >> 27)) * UINT64_C(0x94d049bb133111eb);
    return x ^ (x >> 31);
}

enum { PAGE = 4096, MAX = 131072, MAX_B = 8192 };
typedef struct { unsigned char *base, *data; size_t bytes, extent; } Buf;
static Buf buffer(size_t bytes, int offset) {
    size_t extent = (bytes + 2*PAGE - 1) / PAGE * PAGE;
    void *p = mmap(NULL, extent+2*PAGE, PROT_NONE, MAP_PRIVATE|MAP_ANONYMOUS, -1, 0);
    assert(p != MAP_FAILED);
    unsigned char *base = (unsigned char *)p + PAGE;
    assert(!mprotect(base, extent, PROT_READ|PROT_WRITE));
    return (Buf){base, base+(offset<0 ? extent-bytes : (size_t)offset), bytes, extent};
}
static void protect(Buf b) { assert(!mprotect(b.base,b.extent,PROT_READ)); }
static void release(Buf b) { assert(!munmap(b.base-PAGE,b.extent+2*PAGE)); }
static int changed(unsigned char *lo, unsigned char *hi, unsigned char paint) {
    for (; lo<hi; ++lo) if (*lo!=paint) return 1;
    return 0;
}
static int outside(Buf b, unsigned char paint) {
    return changed(b.base,b.data,paint) || changed(b.data+b.bytes,b.base+b.extent,paint);
}

typedef struct { Buf x,q,y; U n,m; } Input;
static Input prepare(U n,U m,U kind,int edge,int testing) {
    Buf X = buffer(n*8, edge*8), Q = buffer(m*8,edge*4);
    Buf Y = buffer(task=='T' ? 0 : task=='B' ? m*4 : n*8, edge*(task=='B'?4:8));
    U *x = (U*)X.data;
    U phase = state%128;
    W *q = (W*)Q.data;
    for (U i=0; i<n; ++i) {
        U v = random64();
        if (task=='C' || task=='D') {
            U p = random64()%100;
            int keep = kind==0 ? p<50 : kind==1 ? p<4 : kind==2 ? p<96 :
                       kind==3 ? (i+phase)%128<64 : kind==4;
            if (testing && i<2) v = i ? UINT64_MAX : 0;
            if (testing && kind==6) keep = (i%2)==0;
            if (testing && kind==7) { v = 42; keep = (i%5)!=0; }
            x[i] = (v&~(U)1) | (keep==(task=='C'));
        } else if (task=='T') {
            x[i] = kind==0 ? v : kind==1 ? UINT64_C(0x123456789deadbee) :
                   kind==2 ? -(i&1) : kind==3 ? UINT64_MAX : -(U)(i>=kind-3);
        } else {
            x[i] = kind==4 ? UINT64_MAX : kind==5 ? 0 : v;
        }
    }
    for (U j=0; j<m; ++j) {
        W bits = 64*n, a = random64()%(bits+1), b = random64()%(bits+1);
        if (kind==1) b = a+random64()%120;
        if (kind==2) { a &= ~63u; b &= ~63u; }
        if (kind==3 && j%4) { a=q[2*j-2]; b=q[2*j-1]; }
        if (b>bits) b=bits;
        if (a>b) { W t=a; a=b; b=t; }
        if (testing && j==0) { a=0; b=bits; }
        if (testing && j==1) a=b=bits;
        if (testing && j==2 && n) { a=1; b=63; }
        if (testing && j==3 && n>1) { a=63; b=65; }
        if (testing && j==4 && n) { a=bits-1; b=bits; }
        q[2*j]=a; q[2*j+1]=b;
    }
    protect(X); protect(Q);
    memset(Y.base, edge<0 ? 0x5d : 0x92, Y.extent);
    return (Input){X,Q,Y,n,m};
}

// No lookup-and-permute, packed stores or lane arithmetic in these oracles.
static Pair oracle(Input in, void *out) {
    const U *x=(U*)in.x.data;
    const W *q=(W*)in.q.data;
    Pair r={0,0};
    if (task=='B') {
        static W prefix[MAX_B*64+1];
        for (U i=0;i<in.n*64;++i) prefix[i+1]=prefix[i]+((x[i/64]>>(i%64))&1);
        for (U j=0;j<in.m;++j) ((W*)out)[j]=prefix[q[2*j+1]]-prefix[q[2*j]];
    } else if (task=='T') {
        static unsigned char bits[256];
        for (U i=1;i<256;++i) bits[i]=bits[i/2]+(i%2);
        for (U i=1;i<in.n;++i) {
            U d=x[i]^x[i-1];
            for (int j=0;j<8;++j) { r.count+=bits[d%256]; d/=256; }
        }
    } else {
        for (U i=0;i<in.n;++i)
            if (x[i]%2==(task=='C')) { ((U*)out)[r.count++]=x[i]; r.sum+=x[i]; }
    }
    return r;
}

static Buf stack;
static unsigned calls,depth;
static void validate(Worker w,Input a,U kind,int edge) {
    U n=a.n, m=a.m;
    unsigned char paint=edge<0 ? 0x5d : 0x92;
    static U packed[MAX];
    static W bitmap[MAX_B];
    void *ref=task=='B' ? (void*)bitmap : (void*)packed;
    Pair expected=oracle(a,ref), got;
    // 16-byte alignment before call leaves 8 bytes of lower paint.
    memset(stack.base,paint,stack.extent);
    unsigned char *top=stack.base+PAGE+16;
    U args[]={ (U)a.x.data,n,(U)(task=='B' ? a.q.data : a.y.data),m,
               (U)a.y.data,(U)(stack.base-PAGE) };
    int abi=probe(w.addr,args,top,&got);
    unsigned d=PAGE;
    while (d && top[-8-(int)d]==paint) --d;
    if (d>depth) depth=d;
    int bounds=outside(a.y,paint) || changed(stack.base,stack.base+8,paint) ||
               changed(top,stack.base+stack.extent,paint);
    int wrong = task=='T' ? got.count!=expected.count :
                task=='B' ? memcmp(a.y.data,ref,4*m) :
                got.count!=expected.count || got.sum!=expected.sum ||
                memcmp(a.y.data,ref,8*expected.count);
    if (abi || bounds || wrong) {
        fprintf(stderr,"n=%lu m=%lu kind=%lu edge=%d abi=%d bounds=%d wrong=%d\n",
                n,m,kind,edge,abi,bounds,wrong);
        exit(1);
    }
    release(a.x); release(a.q); release(a.y);
    ++calls;
}
static void check(Worker w,U n,U m,U kind,int edge) {
    state=330001 + 99991*n + 137*m + kind;
    validate(w,prepare(n,m,kind,edge,1),kind,edge);
}
static void tests(Worker w) {
    stack=buffer(PAGE+16,0);
    U limit=task=='B' ? MAX_B : MAX;
    for (U n=0;n<=limit;++n) {
        if (n>131 && n<limit-3 && (n&(n-1)) && ((n-1)&(n-2)) && ((n+1)&n)) continue;
        U kinds=task=='T' ? 4+(n>1 && n<68 ? n-1 : 0) : task=='B' ? 6 : 8;
        for (U k=0;k<kinds;++k)
            for (int edge=-1;edge<=(n<33);++edge)
                check(w,n,task=='B' ? (n>=MAX_B-5 ? MAX_B : n+5) : 0,k,edge);
    }
    if (task=='B')
        for (U k=0;k<6;++k) for (int edge=-1;edge<=1;++edge) {
            check(w,0,0,k,edge); check(w,MAX_B,0,k,edge);
            check(w,0,MAX_B,k,edge); check(w,1,MAX_B,k,edge);
        }

}

static U now(void) {
    struct timespec t;
    assert(!clock_gettime(CLOCK_MONOTONIC_RAW,&t));
    return (U)t.tv_sec*1000000000+t.tv_nsec;
}
enum { ITEMS=32 };
static Input pool[ITEMS];
static unsigned batch,count;
static volatile U sink;

static void setup(unsigned cls,U seed) {
    U n[ITEMS],m=0;
    state=seed*17+cls;
    count=1;
    if (task=='T' || ((task=='C'||task=='D') && cls==4)) {
        count=ITEMS;
        if (cls==4) cls=0;
        batch=cls==0 ? 2048 : cls==1 ? 128 : 1;
        for (unsigned i=0;i<ITEMS;++i) {
            n[i]=cls==0 ? i : cls==1 ? 129+4*i+2*(random64()&1) : MAX-i;
            unsigned j=random64()%(i+1);
            U t=n[i]; n[i]=n[j]; n[j]=t;
        }
        cls=0;
    } else if (task=='B') {
        n[0]=cls==4 ? 4096+seed%17 : 2048+seed%31;
        m=cls==4 ? 5 : 1024+seed%7;
        batch=cls==4 ? 256 : cls==1 ? 64 : 4;
        if (cls==4) cls=0;
    } else {
        n[0]=32768+seed%31;
        batch=24;
    }
    for (unsigned i=0;i<count;++i)
        pool[i]=prepare(n[i],m,cls,(i+seed)%2,0);
}
static U timed(Worker w) {
    U acc=0, start=now();
    if (task=='T') {
        for (unsigned j=0;j<batch;++j) for (unsigned i=0;i<count;++i) {
            Input *p=pool+i;
            acc+=w.transition((U*)p->x.data,p->n);
        }
    } else if (task=='B') {
        Input *p=pool;
        for (unsigned j=0;j<batch;++j)
            w.scan((U*)p->x.data,p->n,(W*)p->q.data,p->m,(W*)p->y.data,
                   (W*)(p->q.base-PAGE));
    } else {
        for (unsigned j=0;j<batch;++j) for (unsigned i=0;i<count;++i) {
            Input *p=pool+i;
            Pair r=w.compact((U*)p->x.data,p->n,(U*)p->y.data);
            acc+=r.count+r.sum;
        }
    }
    U elapsed=now()-start;
    sink^=acc;
    return elapsed;
}

int main(int argc,char **argv) {
    assert(argc>=5 && sysconf(_SC_PAGESIZE)==PAGE);
    task=argv[2][0];
    if (!strcmp(argv[1],"test")) {
        Worker worker=load(argv[4]);
        tests(worker);
        // Replay every timing pool once on the protected stack before admission.
        for (int j=5;j<argc;++j) {
            U seed=strtoul(argv[j],NULL,10);
            for (unsigned cls=0;cls<(task=='T'?3u:5u);++cls) {
                setup(cls,seed);
                for (unsigned i=0;i<count;++i)
                    validate(worker,pool[i],cls,(i+seed)%2);
            }
        }
        printf("%u %u\n",calls,depth);
        return 0;
    }
    unsigned size=argc-4;
    Worker w[size];
    for (unsigned i=0;i<size;++i) {
        w[i]=load(argv[i+4]);
        printf("%p ",w[i].addr);
    }
    puts(""); fflush(stdout);
    unsigned cls,more;
    while (scanf("%u",&cls)==1) {
        setup(cls,strtoul(argv[3],NULL,10));
        for (unsigned i=0;i<size;++i) timed(w[i]);
        printf("%u %lu",count*batch,pool[0].m);
        for (unsigned i=0;i<count;++i) printf(" %lu",pool[i].n);
        puts(""); fflush(stdout);
        while (scanf("%u",&more)==1 && more) {
            for (unsigned i=0;i<size;++i) {
                unsigned id;
                assert(scanf("%u",&id)==1 && id<size);
                printf("%lu ",timed(w[id]));
            }
            puts(""); fflush(stdout);
        }
        for (unsigned i=0;i<count;++i) {
            release(pool[i].x); release(pool[i].q); release(pool[i].y);
        }
    }
}
