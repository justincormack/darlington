// Native tests run in a separate process per worker and placement.
#define _GNU_SOURCE
#include <assert.h>
#include <dlfcn.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <time.h>
#include <unistd.h>

typedef uint64_t (*pair_fn)(const uint64_t *, size_t);
typedef void (*bitmap_fn)(const uint64_t *, size_t, uint32_t *);
typedef struct { pair_fn pair; bitmap_fn bitmap; uintptr_t addr; } Worker;
extern int probe(void *, const uint64_t *, size_t, uint32_t *, void *, uint64_t *);
static int bitmap;
static size_t limit;
static uint64_t seed;

static uint64_t random64(void) {
    uint64_t x = (seed += UINT64_C(0x9e3779b97f4a7c15));
    x = (x ^ (x >> 30)) * UINT64_C(0xbf58476d1ce4e5b9);
    x = (x ^ (x >> 27)) * UINT64_C(0x94d049bb133111eb);
    return x ^ (x >> 31);
}

static Worker load(const char *name) {
    void *h = dlopen(name, RTLD_LOCAL | RTLD_NOW);
    if (!h) { fprintf(stderr, "%s\n", dlerror()); exit(2); }
    void *p = dlsym(h, "worker");
    assert(p);
    return (Worker){(pair_fn)p, (bitmap_fn)p, (uintptr_t)p};
}

static const size_t page = 4096;
static size_t rounded(size_t bytes) { return (bytes + page - 1) / page * page; }
static void *guarded(size_t size) {
    size_t extent = rounded(size);
    void *p = mmap(NULL, extent + 2*page, PROT_NONE, MAP_PRIVATE|MAP_ANONYMOUS, -1, 0);
    assert(p != MAP_FAILED);
    char *base = (char *)p + page;
    assert(!mprotect(base, extent, PROT_READ|PROT_WRITE));
    return base;
}

// Slow arithmetic reference, independent of how workers partition the loop.
static unsigned ones(uint64_t x) {
    unsigned k = 0;
    while (x) { k += x & 1; x >>= 1; }
    return k;
}

static void tests(Worker w) {
    const size_t bx = rounded(8*limit), by = rounded(4*(limit+1));
    uint64_t *a = guarded(bx);
    uint32_t *b = guarded(by);
    char *stack = guarded(page+16);
    char *top = stack + page + 16;
    uint32_t *oracle = malloc(by);
    assert(oracle);
    unsigned calls = 0;
    for (size_t n=0; n<=limit; ++n) {
        if (n>131 && n<limit-31 &&
            (n&(n-1)) && ((n-1)&(n-2)) && ((n+1)&n)) continue;
        // Test both the lower and upper guards. For n=0 one call
        // points directly at an inaccessible page.
        for (int end=0; end<=1; ++end) {
            uint64_t *x = a + (end ? bx/8 - n : 0);
            uint32_t *y = b + (end ? by/4 - (n+1) : 0);
            for (size_t p=0; p < 4 + (n<68 && !bitmap && n ? n-1 : 0); ++p) {
                seed = 310001 + n*256 + p;
                assert(!mprotect(a, bx, PROT_READ|PROT_WRITE));
                for (size_t i=0; i<n; ++i) {
                    if (!p) x[i] = random64();
                    else if (p==1) x[i] = UINT64_C(0x123456789deadbee);
                    else if (p==2) x[i] = -(uint64_t)(i&1);
                    else if (p==3) x[i] = UINT64_MAX;
                    else x[i] = -(uint64_t)(i>=p-3);
                }
                assert(!mprotect(a, bx, PROT_READ));
                uint64_t want = 0;
                if (bitmap) {
                    memset(b, end ? 0x93 : 0x5e, by);
                    oracle[0] = 0;
                    for (size_t i=0; i<n; ++i) {
                        oracle[i+1] = oracle[i] + ones(x[i]);
                        y[i] = (uint32_t)random64();
                    }
                    y[n] = (uint32_t)random64();
                } else {
                    for (size_t i=1; i<n; ++i) want += ones(x[i] ^ x[i-1]);
                }
                memset(stack, end ? 0x88 : 0xc7, page*2);
                uint64_t got = 0;
                int abi = probe((void *)w.addr, x, n, bitmap ? y : NULL, top, &got);
                for (size_t i=0; i<page*2; ++i)
                    if ((i<8 || i>=page+16) && (unsigned char)stack[i] != (end ? 0x88 : 0xc7))
                        abi |= 2;
                int wrong = bitmap ? memcmp(y,oracle,4*(n+1)) != 0 : got!=want;
                if (bitmap) {
                    unsigned char *raw = (unsigned char *)b;
                    for (size_t i=0; i<by; ++i)
                        if ((raw+i<(unsigned char *)y || raw+i>=(unsigned char *)(y+n+1))
                            && raw[i] != (end ? 0x93 : 0x5e)) wrong |= 2;
                }
                if (abi || wrong) {
                    fprintf(stderr,"n=%zu end=%d p=%zu abi=%d wrong=%d\n",n,end,p,abi,wrong);
                    exit(1);
                }
                ++calls;
            }
        }
    }
    printf("%u\n",calls);
}

static uint64_t now(void) {
    struct timespec t;
    assert(!clock_gettime(CLOCK_MONOTONIC_RAW,&t));
    return (uint64_t)t.tv_sec*1000000000 + t.tv_nsec;
}

enum { ITEMS = 32 };
static size_t sizes[ITEMS];
static uint64_t *inputs[ITEMS];
static uint32_t *outputs[ITEMS];
static volatile uint64_t sink;
static unsigned batch;
static void prepare(int cls) {
    seed = 310031 + cls;
    batch = cls == 0 ? 24576 : cls == 1 ? 1536 : (bitmap ? 32 : 2);
    for (int i=0; i<ITEMS; ++i) {
        // Independent lengths, pooled in shuffled order for each class.
        sizes[i] = cls == 0 ? (size_t)i : cls == 1 ? 129 + 4*i + 2*(random64()&1) : limit - i;
        int j = random64()%(i+1);
        size_t t = sizes[i]; sizes[i] = sizes[j]; sizes[j] = t;
    }
    for (int i=0; i<ITEMS; ++i) {
        size_t n = sizes[i];
        inputs[i] = realloc(inputs[i], (n+1)*8);
        outputs[i] = realloc(outputs[i], (n+1)*4);
        assert(inputs[i] && outputs[i]);
        for (size_t j=0; j<n; ++j) inputs[i][j] = random64();
        memset(outputs[i],0xad,(n+1)*4);
    }
}

static uint64_t time_worker(Worker w, unsigned reps) {
    uint64_t s = 0;
    uint64_t start = now();
    if (bitmap) {
        for (unsigned j=0; j<reps; ++j)
            for (int i=0; i<ITEMS; ++i) w.bitmap(inputs[i], sizes[i], outputs[i]);
    } else {
        for (unsigned j=0; j<reps; ++j)
            for (int i=0; i<ITEMS; ++i) s += w.pair(inputs[i], sizes[i]);
    }
    uint64_t dt = now()-start;
    sink ^= s;
    return dt;
}

int main(int argc, char **argv) {
    assert(argc>=4 && sysconf(_SC_PAGESIZE)==4096);
    bitmap = !strcmp(argv[2],"bitmap");
    limit = bitmap ? 8192 : 131072;
    if (!strcmp(argv[1],"test")) {
        tests(load(argv[3]));
        return 0;
    }
    unsigned count = argc-3;
    Worker w[count];
    for (unsigned i=0;i<count;++i) {
        w[i] = load(argv[i+3]);
        printf("%" PRIxPTR " ",w[i].addr);
    }
    puts(""); fflush(stdout);
    int cls;
    while (scanf("%d",&cls)==1) {
        prepare(cls);
        for (unsigned i=0; i<count; ++i) time_worker(w[i], batch);
        printf("%u",batch*ITEMS);
        for (int i=0; i<ITEMS; ++i) printf(" %zu",sizes[i]);
        puts(""); fflush(stdout);
        int more;
        while (scanf("%d",&more)==1 && more) {
            for (unsigned i=0; i<count; ++i) {
                unsigned id;
                assert(scanf("%u",&id)==1 && id<count);
                printf("%" PRIu64 " ",time_worker(w[id],batch));
            }
            puts(""); fflush(stdout);
        }
    }
}
