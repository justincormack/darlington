#include "api.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

extern V vmadd(const V *) __attribute__((weak));

enum { N = 4096 };
static _Alignas(64) V inputs[N][4];
typedef struct {
    V p[4], add, sub, mul, value, madd;
    uint64_t len, cmp;
} Case;

#define CHECK(expr) do { if (!(expr)) { \
    fprintf(stderr, "Case %d failed %s\n", i, #expr); exit(1); \
} } while (0)

static int equal(V a, V b) {
    return a.lo == b.lo && a.hi == b.hi;
}

static void check(void) {
    int i=0;
    Case c;
    const uint64_t caps[] = {0, 1, 2, 3, UINT64_MAX};
    while (fread(&c, sizeof c, 1, stdin)) {
        V tmp[4], *p = i<N ? inputs[i] : tmp;
        memcpy(p, c.p, sizeof c.p);
        CHECK(vlen(p) == c.len);
        CHECK(vcmp(p) == c.cmp);
        CHECK(equal(vadd(p), c.add));
        CHECK(equal(vsub(p), c.sub));
        CHECK(equal(vmul(p), c.mul));
        CHECK(equal(poly(p), c.value));
        if (vmadd) CHECK(equal(vmadd(p), c.madd));
        for (unsigned j=0; j<sizeof caps/sizeof *caps; ++j) {
            uint64_t len = c.value.hi ? 2 : c.value.lo != 0;
            uint64_t cap = caps[j];
            uint64_t status = cap>2 ? 255 : len>cap ? 254 : len;
            uint64_t out[] = {7, ~c.value.lo, ~c.value.hi, 9};
            CHECK(client(p, out+1, cap) == status);
            CHECK(out[0]==7 && out[3]==9);
            CHECK(out[1] == (status==1 || status==2 ? c.value.lo : ~c.value.lo));
            CHECK(out[2] == (status==2 ? c.value.hi : ~c.value.hi));
        }
        CHECK(!memcmp(p, c.p, sizeof c.p));
        ++i;
    }
    CHECK(i>=N && feof(stdin) && !ferror(stdin));
}

static uint64_t now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC_RAW, &t);
    return 1000000000ULL*t.tv_sec + t.tv_nsec;
}

// Each call is external to this translation unit. No LTO.
#define MEASURE(call) do { \
    for (int pass=0; pass<2; pass++) { \
        unsigned repeat = pass ? count : 16; \
        uint64_t start=now(); \
        while (repeat--) for (int k=0; k<N; ++k) call; \
        uint64_t elapsed=now()-start; \
        if (pass) printf("%s %lu\n", #call, elapsed); \
    } \
} while (0)

int main(int argc, char **argv) {
    if (argc!=3) return 2;
    check();
    unsigned count=atoi(argv[1]);
    uint64_t out[2];
    MEASURE(client(inputs[k],out,2));
    if (atoi(argv[2])) {
        count=64;
        MEASURE(vlen(inputs[k]));
        MEASURE(vcmp(inputs[k]));
        MEASURE(vadd(inputs[k]));
        MEASURE(vsub(inputs[k]));
        MEASURE(vmul(inputs[k]));
        MEASURE(poly(inputs[k]));
        if (vmadd) MEASURE(vmadd(inputs[k]));
        MEASURE(client(inputs[k],out,0));
        MEASURE(client(inputs[k],out,3));
    }
}
