#include <stddef.h>
#include <stdint.h>

typedef uint64_t u64;
typedef uint32_t u32;
typedef char bytes32 __attribute__((vector_size(32)));
typedef uint16_t halves16 __attribute__((vector_size(32)));
typedef u64 words4 __attribute__((vector_size(32)));

#define NIBBLE_COUNTS 0, 1, 1, 2, 1, 2, 2, 3, 1, 2, 2, 3, 2, 3, 3, 4
#define COUNT_FOUR(acc, ptr) do {                                       \
    bytes32 data;                                                       \
    __builtin_memcpy(&data, (ptr), sizeof data);                        \
    bytes32 low = data & 15;                                            \
    bytes32 high = (bytes32)((halves16)data >> 4) & 15;                \
    bytes32 counts = __builtin_ia32_pshufb256(table, low)               \
                   + __builtin_ia32_pshufb256(table, high);             \
    (acc) += (words4)__builtin_ia32_psadbw256(counts, (bytes32){0});   \
} while (0)

#define REDUCE(acc) ((u32)((acc)[0] + (acc)[1] + (acc)[2] + (acc)[3]))
#define COUNT_WORD(word) ((u32)__builtin_popcountll(word))

static __attribute__((noinline)) u32 scalar_count(u64 word)
{
    return COUNT_WORD(word);
}

void work(const u64 *x, size_t n, const u32 *q, size_t m,
          u32 *out, u32 *scratch)
{
    (void)n;
    (void)scratch;
    const bytes32 table = { NIBBLE_COUNTS, NIBBLE_COUNTS };

    for (size_t j = 0; j < m; ++j) {
        u32 lo = q[2 * j];
        u32 hi = q[2 * j + 1];
        size_t first = lo / 64;
        size_t end = hi / 64;
        size_t i = first;
        words4 sums = {0};
        words4 next_sums = {0};

        for (; end - i >= 8; i += 8) {
            COUNT_FOUR(sums, x + i);
            COUNT_FOUR(next_sums, x + i + 4);
        }
        if (end - i >= 4) {
            COUNT_FOUR(sums, x + i);
            i += 4;
        }

        sums += next_sums;
        u32 total = REDUCE(sums);
        for (; i < end; ++i)
            total += scalar_count(x[i]);

        u32 low_bits = lo % 64;
        u32 high_bits = hi % 64;
        if (low_bits)
            total -= scalar_count(x[first] & (((u64)1 << low_bits) - 1));
        if (high_bits)
            total += scalar_count(x[end] & (((u64)1 << high_bits) - 1));
        out[j] = total;
    }
}
