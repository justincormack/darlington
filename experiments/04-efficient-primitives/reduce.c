#include <lean/lean.h>
#if __BYTE_ORDER__ != __ORDER_LITTLE_ENDIAN__
#error Requires little-endian words
#endif

static inline uint64_t sum(const uint8_t *p, size_t n) {
    uint64_t total = 0;
    for (size_t i=0;i<n;i++) {
        uint64_t x;
        __builtin_memcpy(&x, p+i*8, 8);
        total += x;
    }
    return total;
}

uint64_t general(const uint8_t *p, size_t n) { return sum(p,n); }
uint64_t aligned(const uint8_t *p, size_t n) {
    return sum(__builtin_assume_aligned(p,16),n);
}
