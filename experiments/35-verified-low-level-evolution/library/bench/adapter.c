#include "api.h"

uint64_t client(const V *p, uint64_t *out, uint64_t cap) {
    if (cap > 2) return 255;
    V y = poly(p);
    uint64_t len = y.hi ? 2 : y.lo != 0;
    if (len > cap) return 254;
    if (len) out[0] = y.lo;
    if (len == 2) out[1] = y.hi;
    return len;
}
