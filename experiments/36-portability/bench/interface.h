#include <stdint.h>
#include <stddef.h>
typedef uint64_t W;
typedef struct { const W *p; W n,cap; } Desc;
W step(W *d,const W *a,const W *b,W n,W m);
W length36(const W *a,W n);
int compare36(Desc a, Desc b);
W accumulate(const Desc *xs,W count,W *out,W cap,W *scratch,W sc);
W add36(const Desc *xs,W *out,W cap,W *scratch,W sc);
#if LEVEL>=1
W seed(W *d,const W *a,W n);
W seeded(const Desc *xs,W count,W *out,W cap,W *scratch,W sc,const Desc *initial);
#endif
#if LEVEL>=2
W fold(W *scratch,W live,const Desc *xs,W count);
#endif
#if LEVEL>=3
W publish(W *out,W cap,const W *scratch,W len);
W inplace(const Desc *xs,W count,W *out,W cap,W *scratch,W sc);
#endif
