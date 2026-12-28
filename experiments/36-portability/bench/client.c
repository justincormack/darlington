#include "interface.h"
#include <string.h>

_Static_assert(sizeof(Desc) == 24 && offsetof(Desc,n) == 8 && offsetof(Desc,cap) == 16,
               "worker layout");

W length36(const W *a, W n) {
    while (n && !a[n-1]) --n;
    return n;
}

int compare36(Desc a, Desc b) {
    W n = length36(a.p,a.n), m = length36(b.p,b.n);
    if (n != m) return n < m ? -1 : 1;
    while (n) {
        --n;
        if (a.p[n] != b.p[n]) return a.p[n] < b.p[n] ? -1 : 1;
    }
    return 0;
}

static int invalid(const Desc *x) {
    return x->n > x->cap || x->cap > 4096;
}

static W run(const Desc *xs, W count, W *out, W cap, W *s, W sc,
             const Desc *initial) {
    if (count > 4096 || cap > 4097) return UINT64_MAX;
    if (initial && invalid(initial)) return UINT64_MAX;
    for (W i=0; i<count; ++i)
        if (invalid(xs+i)) return UINT64_MAX;
    if (sc < 4097 || sc > 8194) return UINT64_MAX-1;

    W live = 0;
#if LEVEL >= 1
    if (initial) live = seed(s,initial->p,initial->n);
#endif
#if LEVEL >= 2
    live = fold(s,live,xs,count);
#else
    for (W i=0; i<count; ++i) {
        W m = xs[i].n;
        if (live < m) {
            memset(s+live,0,(m-live)*sizeof(W));
            live = m;
        }
        // Even 4097 maximal operands sum to less than 2^(64*4097).
        if (step(s,s,xs[i].p,live,m)) s[live++] = 1;
        live = length36(s,live);
    }
#endif
#if LEVEL >= 3
    return publish(out,cap,s,live);
#else
    if (cap < live) return UINT64_MAX-2;
    if (live) memcpy(out,s,live*sizeof(W));
    return live;
#endif
}

W accumulate(const Desc *xs, W count, W *out, W cap, W *s, W sc) {
    return run(xs,count,out,cap,s,sc,NULL);
}

W add36(const Desc *xs, W *out, W cap, W *s, W sc) {
    return run(xs,2,out,cap,s,sc,NULL);
}

#if LEVEL >= 1
W seeded(const Desc *xs, W count, W *out, W cap, W *s, W sc,
         const Desc *initial) {
    return run(xs,count,out,cap,s,sc,initial);
}
#endif

#if LEVEL >= 3
W inplace(const Desc *xs, W count, W *out, W cap, W *s, W sc) {
    return run(xs,count,out,cap,s,sc,NULL);
}
#endif
