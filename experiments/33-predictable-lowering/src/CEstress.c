#include <stddef.h>
#include <stdint.h>

typedef uint64_t u64;
typedef unsigned char bytes8 __attribute__((vector_size(8)));
typedef int i32x8 __attribute__((vector_size(32)));
typedef u64 u64x4 __attribute__((vector_size(32)));
typedef double f64x4 __attribute__((vector_size(32)));

typedef struct {
    u64 count, sum;
} result;

/* Each selected lane contributes its low and high dwords, in that order.
   Uncommitted lanes repeat the first input word. */
static const unsigned char selectors[16][8] = {
    {0, 1, 0, 1, 0, 1, 0, 1},
    {0, 1, 0, 1, 0, 1, 0, 1},
    {2, 3, 0, 1, 0, 1, 0, 1},
    {0, 1, 2, 3, 0, 1, 0, 1},
    {4, 5, 0, 1, 0, 1, 0, 1},
    {0, 1, 4, 5, 0, 1, 0, 1},
    {2, 3, 4, 5, 0, 1, 0, 1},
    {0, 1, 2, 3, 4, 5, 0, 1},
    {6, 7, 0, 1, 0, 1, 0, 1},
    {0, 1, 6, 7, 0, 1, 0, 1},
    {2, 3, 6, 7, 0, 1, 0, 1},
    {0, 1, 2, 3, 6, 7, 0, 1},
    {4, 5, 6, 7, 0, 1, 0, 1},
    {0, 1, 4, 5, 6, 7, 0, 1},
    {2, 3, 4, 5, 6, 7, 0, 1},
    {0, 1, 2, 3, 4, 5, 6, 7},
};

#define COMPACT_FOUR(src, dst, count, sums) do {                           \
    u64x4 words;                                                            \
    __builtin_memcpy(&words, (src), sizeof words);                          \
    unsigned mask = __builtin_ia32_movmskpd256((f64x4)(words << 63));       \
    bytes8 row;                                                             \
    __builtin_memcpy(&row, selectors[mask], sizeof row);                    \
    i32x8 indices = __builtin_convertvector(row, i32x8);                     \
    i32x8 packed = __builtin_ia32_permvarsi256((i32x8)words, indices);      \
    __builtin_memcpy((dst) + (count), &packed, sizeof packed);              \
    (count) += __builtin_popcount(mask);                                    \
    u64x4 keep = 0 - (words & 1);                                          \
    (sums) += words & keep;                                                 \
} while (0)

#define COMPACT_ONE(value, dst, count, sum) do { \
    u64 word = (value);                          \
    if (word & 1) {                              \
        (dst)[(count)++] = word;                 \
        (sum) += word;                           \
    }                                            \
} while (0)

static __attribute__((noinline)) result
finish_tail(const u64 *x, size_t n, u64 *out, size_t i, size_t count, u64 sum)
{
    for (; i < n; ++i)
        COMPACT_ONE(x[i], out, count, sum);
    return (result){count, sum};
}

result work(const u64 *x, size_t n, u64 *out)
{
    size_t count = 0;
    u64x4 sums = {0, 0, 0, 0};
    u64x4 sums2 = {0, 0, 0, 0};
    size_t i = 0;
    for (; i + 8 <= n; i += 8) {
        COMPACT_FOUR(x + i, out, count, sums);
        COMPACT_FOUR(x + i + 4, out, count, sums2);
    }
    if (i + 4 <= n) {
        COMPACT_FOUR(x + i, out, count, sums);
        i += 4;
    }
    sums += sums2;

    sums += __builtin_shufflevector(sums, sums, 2, 3, 0, 1);
    u64 sum = sums[0] + sums[1];
    return finish_tail(x, n, out, i, count, sum);
}
