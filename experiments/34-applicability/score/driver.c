// One process per link, one clock around the complete ordered mix.
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/resource.h>
#include <time.h>

typedef uint64_t U;
extern void initB(void);
extern U runA(int, int, U, int);
extern U runB(int, int, U, int);

static U now(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC_RAW, &t)) abort();
    return (U)t.tv_sec * 1000000000 + t.tv_nsec;
}

int main(void) {
    initB();
    int n;
    while (scanf("%d", &n) == 1) {
        if (n < 1 || n > 64) abort();
        struct call { int b, fast, p, reps; U seed; } calls[64];
        U digest[64], times[65];
        for (int i = 0; i < n; ++i) {
            struct call *c = &calls[i];
            if (scanf("%d %d %d %d %" SCNu64, &c->b, &c->fast, &c->p,
                      &c->reps, &c->seed) != 5) abort();
        }
        times[0] = now();
        for (int i = 0; i < n; ++i) {
            struct call c = calls[i];
            digest[i] = (c.b ? runB : runA)(c.fast, c.p, c.seed, c.reps);
            times[i+1] = now();
        }
        struct rusage r;
        if (getrusage(RUSAGE_SELF, &r)) abort();
        printf("%" PRIu64 " %ld", times[n]-times[0], r.ru_maxrss);
        for (int i = 0; i < n; ++i)
            printf(" %" PRIu64 " %" PRIu64, times[i+1]-times[i], digest[i]);
        puts("");
        fflush(stdout);
    }
}
