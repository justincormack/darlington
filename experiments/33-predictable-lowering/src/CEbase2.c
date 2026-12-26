#include <stddef.h>
#include <stdint.h>

typedef uint64_t u64;
typedef struct { u64 count, sum; } result;

typedef u64 u64x4 __attribute__((vector_size(32)));
typedef double f64x4 __attribute__((vector_size(32)));
typedef int i32x8 __attribute__((vector_size(32)));
typedef unsigned char u8x8 __attribute__((vector_size(8)));

// Each pair selects the low and high dwords of one input word.
// Uncommitted pairs select word zero.
static const u8x8 selectors[16] = {
    {0,1, 0,1, 0,1, 0,1},
    {0,1, 0,1, 0,1, 0,1},
    {2,3, 0,1, 0,1, 0,1},
    {0,1, 2,3, 0,1, 0,1},
    {4,5, 0,1, 0,1, 0,1},
    {0,1, 4,5, 0,1, 0,1},
    {2,3, 4,5, 0,1, 0,1},
    {0,1, 2,3, 4,5, 0,1},
    {6,7, 0,1, 0,1, 0,1},
    {0,1, 6,7, 0,1, 0,1},
    {2,3, 6,7, 0,1, 0,1},
    {0,1, 2,3, 6,7, 0,1},
    {4,5, 6,7, 0,1, 0,1},
    {0,1, 4,5, 6,7, 0,1},
    {2,3, 4,5, 6,7, 0,1},
    {0,1, 2,3, 4,5, 6,7}
};

#define COMPACT_FOUR(src, dst, count, sums) do {                         \
    u64x4 words;                                                         \
    __builtin_memcpy(&words, (src), sizeof words);                       \
    const u64x4 signs = words << 63;                                     \
    const unsigned mask = __builtin_ia32_movmskpd256((f64x4)signs);       \
    const i32x8 order = __builtin_convertvector(selectors[mask], i32x8);  \
    const i32x8 packed = __builtin_ia32_permvarsi256((i32x8)words, order); \
    __builtin_memcpy((dst) + (count), &packed, sizeof packed);            \
    (count) += __builtin_popcount(mask);                                 \
    (sums) += words & -(words & 1);                                      \
} while (0)

#define RETAIN_ODD(value, dst, count, sum) do {  \
    const u64 word = (value);                    \
    if (word & 1) {                              \
        (dst)[(count)++] = word;                 \
        (sum) += word;                           \
    }                                            \
} while (0)

static __attribute__((noinline)) result
finish(const u64 *x, size_t i, size_t n, u64 *out, size_t count, u64 sum)
{
    for (; i < n; ++i) {
        RETAIN_ODD(x[i], out, count, sum);
    }
    return (result){count, sum};
}

result work(const u64 *x, size_t n, u64 *out)
{
    size_t count = 0;
    u64x4 sums = {0};
    size_t i = 0;
    for (; n - i >= 4; i += 4) {
        COMPACT_FOUR(x + i, out, count, sums);
    }
    return finish(x, i, n, out, count, __builtin_reduce_add(sums));
}
