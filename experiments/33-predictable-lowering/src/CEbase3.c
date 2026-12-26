#include <stddef.h>
#include <stdint.h>

typedef uint64_t u64;
typedef struct { u64 count, sum; } result;
typedef u64 words4 __attribute__((vector_size(32)));
typedef double doubles4 __attribute__((vector_size(32)));
typedef int dwords8 __attribute__((vector_size(32)));
typedef unsigned char bytes8 __attribute__((vector_size(8)));

/* Low and high dwords of each survivor, padded with copies of word zero. */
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

#define COMPACT_FOUR(src, dst, count, sums) do {                             \
    words4 v;                                                                \
    __builtin_memcpy(&v, (src), sizeof v);                                   \
    words4 signs = v << 63;                                                  \
    unsigned mask = __builtin_ia32_movmskpd256((doubles4)signs);             \
    bytes8 row;                                                              \
    __builtin_memcpy(&row, selectors[mask], sizeof row);                      \
    dwords8 order = __builtin_convertvector(row, dwords8);                    \
    dwords8 packed = __builtin_ia32_permvarsi256((dwords8)v, order);          \
    __builtin_memcpy((dst) + (count), &packed, sizeof packed);                \
    (count) += __builtin_popcount(mask);                                     \
    (sums) += v & -(v & 1);                                                  \
} while (0)

#define RETAIN_ODD(value, dst, state) do {                                   \
    u64 word = (value);                                                      \
    if (word & 1) {                                                          \
        (dst)[(state).count++] = word;                                       \
        (state).sum += word;                                                 \
    }                                                                        \
} while (0)

static __attribute__((noinline)) result
finish(const u64 *x, size_t i, size_t n, u64 *out, result state)
{
    for (; i < n; ++i)
        RETAIN_ODD(x[i], out, state);
    return state;
}

__attribute__((noinline)) result
work(const u64 *x, size_t n, u64 *out)
{
    size_t i = 0, count = 0;
    words4 sums = {0, 0, 0, 0};
    for (; n - i >= 4; i += 4)
        COMPACT_FOUR(x + i, out, count, sums);

    words4 pairs = sums + __builtin_shufflevector(sums, sums, 2, 3, 0, 1);
    result state = {count, pairs[0] + pairs[1]};
    if (i < n)
        state = finish(x, i, n, out, state);
    return state;
}
