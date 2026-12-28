#include <stdint.h>

typedef struct { uint64_t lo, hi; } V;
uint64_t vlen(const V *);
uint64_t vcmp(const V *);
V vadd(const V *);
V vsub(const V *);
V vmul(const V *);
V poly(const V *);
uint64_t client(const V *p, uint64_t *out, uint64_t cap);
