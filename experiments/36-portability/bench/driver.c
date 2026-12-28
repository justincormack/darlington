#define _GNU_SOURCE
#include "interface.h"
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <time.h>
#include <unistd.h>

enum { N=4096, S=N+1, ROWS=12 };
static W state, checks;
#define CHECK(cond) do { if (!(cond)) { \
    fprintf(stderr,"check %" PRIu64 " line %d failed: %s\n",checks,__LINE__,#cond); \
    exit(1); } ++checks; } while(0)

static W draw(void) {
    W x = (state += UINT64_C(0x9e3779b97f4a7c15));
    x = (x ^ (x >> 30))*UINT64_C(0xbf58476d1ce4e5b9);
    x = (x ^ (x >> 27))*UINT64_C(0x94d049bb133111eb);
    return x ^ (x >> 31);
}

static W data[ROWS][S+2], outbuf[S+2], scratch[2*S+2];
static W *const s = scratch+1;
static Desc xs[N];

// Accumulate each column independently before carrying once across columns.
// At most 4097 operands, so every intermediate fits in 77 bits.
static W exact(W *digits, const Desc *x, W count, const Desc *initial) {
    __uint128_t col[S] = {0};
    for (W i=0; i<count+(initial != NULL); ++i) {
        const Desc *v = i<count ? x+i : initial;
        for (W j=0; j<v->n; ++j) col[j] += v->p[j];
    }
    W length=0, carry=0;
    for (W j=0; j<S; ++j) {
        col[j] += carry;
        digits[j] = (W)col[j];
        carry = col[j] >> 64;
        if (digits[j]) length=j+1;
    }
    CHECK(!carry);
    return length;
}

// Force live values across the external call in selected nonvolatile GPRs.
#if defined(__x86_64__)
#define SAVED1 "rbx"
#define SAVED2 "r15"
#elif defined(__aarch64__)
#define SAVED1 "x19"
#define SAVED2 "x28"
#endif
static __attribute__((noinline)) W probe(W *d, const W *a, const W *b, W n, W m) {
    register W u asm(SAVED1) = 0x17264589abcdef11ULL;
    register W v asm(SAVED2) = 0x2837569abcdef011ULL;
    asm volatile("" : "+r"(u), "+r"(v));
    W k=step(d,a,b,n,m);
    asm volatile("" : "+r"(u), "+r"(v));
    CHECK(u==0x17264589abcdef11ULL && v==0x2837569abcdef011ULL);
    return k;
}

static void leaf(W n, W m, int chain) {
    W *a=data[0]+1, *b=data[1]+1;
    W ca[S+2], cb[S+2], ref[S+2];
    for (W i=0; i<n; ++i) a[i]=chain ? UINT64_MAX : draw();
    for (W i=0; i<m; ++i) b[i]=chain ? i==0 : draw();
    memcpy(ca,data[0],sizeof ca);
    memcpy(cb,data[1],sizeof cb);
    memset(outbuf,0x55,sizeof outbuf);
    memcpy(ref,outbuf,sizeof ref);
    W carry=0;
    for (W i=0; i<n; ++i) {
        __uint128_t t=(__uint128_t)a[i]+carry+(i<m ? b[i] : 0);
        ref[i+1]=(W)t;
        carry=t>>64;
    }
    CHECK(probe(outbuf+1,a,m?b:NULL,n,m)==carry);
    CHECK(!memcmp(outbuf,ref,sizeof ref));
    CHECK(!memcmp(ca,data[0],sizeof ca) && !memcmp(cb,data[1],sizeof cb));
    memcpy(ca+1,ref+1,n*sizeof(W));
    CHECK(probe(a,a,m?b:NULL,n,m)==carry);
    CHECK(!memcmp(ca,data[0],sizeof ca) && !memcmp(cb,data[1],sizeof cb));
}

enum op { SUM, ADD, SEEDED, INPLACE };
static void request(enum op op, W count, W cap, int alias) {
    static W snapshot[ROWS][S+2];
    static Desc descriptors[N];
    Desc initial={data[ROWS-1]+1,state%(N+1),N}, original=initial;
    W expected[S], want[S+2], before[S+2], sc=(state&1) ? S : 2*S;
    W n=exact(expected,xs,count,op==SEEDED ? &initial : NULL);
    if (cap==UINT64_MAX) cap=n;
    if (alias) CHECK(count && xs[0].p==data[0]+1);
    memset(outbuf,0xab,sizeof outbuf);
    memset(scratch,0xcd,sizeof scratch);
    memcpy(snapshot,data,sizeof data);
    if (alias) memcpy(before,data[0],sizeof before);
    memcpy(descriptors,xs,count*sizeof(Desc));
    memcpy(want,outbuf,sizeof want);
    if (n<=cap) memcpy((alias?snapshot[0]:want)+1,expected,n*sizeof(W));
    W *out=alias ? data[0]+1 : cap ? outbuf+1 : NULL;
    W got;
    switch (op) {
    case SUM: got=accumulate(count?xs:NULL,count,out,cap,s,sc); break;
    case ADD: got=add36(xs,out,cap,s,sc); break;
#if LEVEL >= 1
    case SEEDED: got=seeded(xs,count,out,cap,s,sc,&initial); break;
#endif
#if LEVEL >= 3
    case INPLACE: got=inplace(xs,count,out,cap,s,sc); break;
#endif
    default: abort();
    }
    CHECK(got==(cap<n ? UINT64_MAX-2 : n));
    CHECK(!memcmp(outbuf,want,sizeof want));
    CHECK(!memcmp(snapshot,data,sizeof data));
    CHECK(!memcmp(descriptors,xs,count*sizeof(Desc)));
    CHECK(!memcmp(&initial,&original,sizeof initial));
    CHECK(scratch[0]==0xcdcdcdcdcdcdcdcdULL);
    for (W j=S; j<=2*S; ++j) CHECK(s[j]==scratch[0]);
    if (alias) memcpy(data[0],before,sizeof before);
}

static void cases(void) {
    CHECK(!probe(NULL,NULL,NULL,0,0));
    CHECK(!length36(NULL,0));
    for (W i=0; i<200; ++i) {
        W n=i<32 ? i : i==32 ? S : draw()%S;
        leaf(n,n,0);
        leaf(n,draw()%(n+1),0);
        leaf(n,n?1:0,1);
    }
    request(SUM,0,0,0);
#if LEVEL >= 1
    Desc zero={NULL,0,0};
    CHECK(!seeded(NULL,0,NULL,0,s,S,&zero));
    request(SEEDED,0,S,0);
#endif
    for (W k=0; k<120; ++k) {
        for (W i=0; i<ROWS; ++i) {
            W n=k<3 ? N : draw()%(k%2 ? 16 : S);
            xs[i]=(Desc){data[i]+1,n,N};
            for (W j=0; j<n; ++j)
                data[i][1+j]=k==0 ? 0 : k<3 ? UINT64_MAX :
                    k%3 && j>=n/3 ? 0 : draw();
        }
        W count=k<3 ? N : k<6 ? 1 : draw()%ROWS;
        for (W i=ROWS; i<count; ++i) xs[i]=xs[1];
        if (k==2) {
            xs[1].n=1;
            data[1][1]=1;
            count=2;
        }
        W ref[S], n=exact(ref,xs,1,NULL);
        CHECK(length36(xs[0].p,xs[0].n)==n);
        int cmp=0;
        for (W j=0; j<N; ++j) {
            W a=ref[j], b=j<xs[1].n ? xs[1].p[j] : 0;
            if (a!=b) cmp=a>b ? 1 : -1;
        }
        CHECK(compare36(xs[0],xs[1])==cmp);
        CHECK(compare36(xs[1],xs[0])==-cmp);
        CHECK(compare36(xs[0],xs[0])==0);
#if LEVEL >= 1
        memset(scratch,0x91,sizeof scratch);
        CHECK(seed(s,xs[0].p,xs[0].n)==n);
        CHECK(!memcmp(s,xs[0].p,xs[0].n*sizeof(W)));
        CHECK(scratch[0]==0x9191919191919191ULL && s[xs[0].n]==scratch[0]);
#endif
#if LEVEL >= 2
        W total[S], l=exact(total,xs,count,NULL);
        memset(s,0x91,S*sizeof(W));
        memcpy(s,ref,n*sizeof(W));
        CHECK(fold(s,count?n:0,count>1?xs+1:NULL,count?count-1:0)==l);
        CHECK(!memcmp(s,total,l*sizeof(W)));
        CHECK(scratch[0]==0x9191919191919191ULL && s[S]==scratch[0]);
#endif
        request(SUM,count,UINT64_MAX,0);
        request(SUM,count,0,0);
        request(ADD,2,S,0);
#if LEVEL >= 1
        request(SEEDED,count,UINT64_MAX,0);
        request(SEEDED,count,1,0);
#endif
#if LEVEL >= 3
        request(INPLACE,count,S,0);
        if (count) {
            request(INPLACE,count,k<3 ? N : 1,1);
            request(INPLACE,count,UINT64_MAX,1);
        }
#endif
        request(ADD,2,k<3 ? N : 1,1);
        request(ADD,2,UINT64_MAX,1);
    }
}

static void boundaries(void) {
    size_t page=sysconf(_SC_PAGESIZE);
    size_t bytes=((S*sizeof(W)+page-1)/page)*page;
    char *mem=mmap(NULL,3*(bytes+page),PROT_NONE,MAP_ANONYMOUS|MAP_PRIVATE,-1,0);
    CHECK(mem!=MAP_FAILED);
    for (int i=0; i<3; ++i)
        CHECK(!mprotect(mem+i*(bytes+page),bytes,PROT_READ|PROT_WRITE));
    W *a=(W *)(mem+bytes)-17;
    W *b=(W *)(mem+2*bytes+page)-1;
    W *d=(W *)(mem+3*bytes+2*page)-S;
    for (int i=0; i<17; ++i) a[i]=UINT64_MAX;
    b[0]=1;
    CHECK(!mprotect(mem,bytes,PROT_READ));
    CHECK(!mprotect(mem+bytes+page,bytes,PROT_READ));
    CHECK(probe(d+S-17,a,b,17,1)==1);
    for (int i=0; i<17; ++i) CHECK(!d[S-17+i]);
    Desc pair[]={{a,17,17},{b,1,1},{NULL,0,0}};
    CHECK(accumulate(pair,3,outbuf,18,d,S)==18 && outbuf[17]==1);
    CHECK(add36(pair,outbuf,18,d,S)==18);
#if LEVEL >= 1
    CHECK(seeded(pair+1,2,outbuf,18,d,S,pair)==18);
#endif
    CHECK(add36(pair,d+S-18,18,s,S)==18);
    // Read-only pages trap even same-value stores on rejected requests.
    CHECK(!mprotect(mem+2*(bytes+page),bytes,PROT_READ));
    CHECK(add36(pair,d,17,s,S)==UINT64_MAX-2);
    CHECK(add36(pair,a,17,s,S)==UINT64_MAX-2);
#if LEVEL >= 1
    CHECK(seeded(pair+1,2,d,17,s,S,pair)==UINT64_MAX-2);
#endif
#if LEVEL >= 3
    CHECK(inplace(pair,3,a,17,s,S)==UINT64_MAX-2);
#endif
    Desc *blocked=(Desc *)(mem+bytes);
    Desc bad[]={{b+1,1,1},{NULL,2,1}};
    CHECK(accumulate(blocked,S,d,1,s,0)==UINT64_MAX);
    CHECK(accumulate(blocked,UINT64_MAX,d,1,s,S)==UINT64_MAX);
    CHECK(accumulate(blocked,1,d,S+1,s,S)==UINT64_MAX);
    CHECK(accumulate(bad,2,outbuf,1,d,S)==UINT64_MAX);
    CHECK(accumulate(bad,2,d,1,s,S)==UINT64_MAX);
    CHECK(add36(bad,outbuf,1,d,S-1)==UINT64_MAX);
    bad[1]=(Desc){NULL,0,S};
    CHECK(accumulate(bad,2,outbuf,1,d,S)==UINT64_MAX);
#if LEVEL >= 1
    CHECK(seeded(bad,1,outbuf,1,d,S,bad+1)==UINT64_MAX);
    CHECK(seeded(bad+1,1,outbuf,1,d,S,bad)==UINT64_MAX);
#endif
    CHECK(accumulate(bad,1,outbuf,1,d,S-1)==UINT64_MAX-1);
    CHECK(accumulate(bad,1,d,1,s,S-1)==UINT64_MAX-1);
    CHECK(accumulate(bad,1,outbuf,1,NULL,2*S+1)==UINT64_MAX-1);
    CHECK(accumulate(NULL,0,NULL,0,NULL,0)==UINT64_MAX-1);
    CHECK(!munmap(mem,3*(bytes+page)));
}

enum kind { DENSE, SPARSE, SHORT, CARRY, ERROR, KERNEL };
static const char *names[]={"dense","sparse","short","carry","error","kernel"};
enum { BATCH=256, TERMS=8, WIDTH=256 };
static Desc inputs[BATCH][TERMS];
static W pool[BATCH][TERMS][WIDTH];
static volatile W sink;

static void prepare(enum kind k) {
    for (int i=0; i<BATCH; ++i) {
        for (int j=0; j<TERMS; ++j) {
            W *a=pool[i][j];
            W n=k==SHORT ? draw()%9 : 64+draw()%193;
            if (k==CARRY && j%2) n=1;
            if (k==KERNEL && j==1) n=draw()%(inputs[i][0].n+1);
            for (W l=0; l<n; ++l)
                a[l]=k==CARRY ? (j%2 ? 1 : UINT64_MAX) :
                     k==SPARSE && l>draw()%16 ? 0 : draw();
            if (k==ERROR) a[n-1]=1;
            inputs[i][j]=(Desc){a,n,WIDTH};
        }
    }
}

static int calls(enum kind k) {
    return k==KERNEL ? 64 : k==SHORT ? BATCH : k==ERROR ? 16 : 8;
}

// Regenerate the timing inputs from the same seed, outside timed runs.
static void workloads(void) {
    for (enum kind k=DENSE; k<=KERNEL; ++k) {
        prepare(k);
        W digits[S];
        for (int i=0; i<calls(k); ++i) {
            Desc *x=inputs[i];
            W n=exact(digits,x,k==KERNEL ? 2 : TERMS,NULL);
            memset(outbuf,0xcc,sizeof outbuf);
            if (k==KERNEL) {
                W m=x[0].n;
                CHECK(probe(outbuf,x[0].p,x[1].p,m,x[1].n)==digits[m]);
                CHECK(!memcmp(outbuf,digits,m*sizeof(W)));
            } else if (k==ERROR) {
                CHECK(n>1);
                CHECK(accumulate(x,TERMS,outbuf,1,s,S-i%2)==UINT64_MAX-2+i%2);
                CHECK(outbuf[0]==0xccccccccccccccccULL);
            } else {
                CHECK(accumulate(x,TERMS,outbuf,S,s,S)==n);
                CHECK(!memcmp(outbuf,digits,n*sizeof(W)));
                CHECK(outbuf[n]==0xccccccccccccccccULL);
            }
        }
    }
}

static __attribute__((noinline)) void batch(enum kind k) {
    W total=0;
    if (k==KERNEL) {
        for (int i=0; i<calls(k); ++i) {
            Desc *x=inputs[i];
            total+=step(outbuf,x[0].p,x[1].p,x[0].n,x[1].n);
        }
    } else {
        for (int i=0; i<calls(k); ++i) {
            W sc=k==ERROR && i%2 ? S-1 : S;
            W cap=k==ERROR ? 1 : S;
            total+=accumulate(inputs[i],TERMS,outbuf,cap,s,sc);
        }
    }
    sink=total;
}

static W ns(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC,&t)) abort();
    return (W)t.tv_sec*1000000000+t.tv_nsec;
}

int main(int argc, char **argv) {
    if (argc!=3) return 2;
    state=strtoull(argv[1],NULL,0);
    W reps=strtoull(argv[2],NULL,0);
    if (!reps) {
        workloads();
        cases();
        boundaries();
        printf("PASS level=%d checks=%" PRIu64 "\n",LEVEL,checks);
        return 0;
    }
    for (enum kind k=DENSE; k<=KERNEL; ++k) {
        prepare(k);
        for (int i=0; i<8; ++i) batch(k);
        W start=ns();
        for (W i=0; i<reps; ++i) batch(k);
        W elapsed=ns()-start;
        printf("%s %" PRIu64 "\n",names[k],elapsed);
    }
}
