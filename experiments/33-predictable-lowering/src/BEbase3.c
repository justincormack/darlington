#include <stddef.h>
#include <stdint.h>

typedef uint64_t u64;
typedef uint32_t u32;
typedef char bytes32 __attribute__((vector_size(32)));
typedef unsigned short words16 __attribute__((vector_size(32)));
typedef u64 sums4 __attribute__((vector_size(32)));
typedef u64 sums2 __attribute__((vector_size(16)));

#define NIBBLE_COUNTS 0, 1, 1, 2, 1, 2, 2, 3, 1, 2, 2, 3, 2, 3, 3, 4
static const bytes32 table = { NIBBLE_COUNTS, NIBBLE_COUNTS };

#define ACCUMULATE_FOUR(acc, src) do {                                      \
    bytes32 data;                                                           \
    __builtin_memcpy(&data, (src), sizeof data);                            \
    bytes32 low = data & 15;                                                \
    bytes32 high = (bytes32)((words16)data >> 4) & 15;                      \
    bytes32 counts = __builtin_ia32_pshufb256(table, low)                   \
                   + __builtin_ia32_pshufb256(table, high);                 \
    (acc) += (sums4)__builtin_ia32_psadbw256(counts, (bytes32){0});         \
} while (0)

#define SCALAR_COUNT(value) ((u32)__builtin_popcountll(value))

static __attribute__((noinline)) u32 count_word(u64 value)
{
    return SCALAR_COUNT(value);
}

void work(const u64 *x, size_t n, const u32 *q, size_t m,
          u32 *out, u32 *scratch)
{
    (void)n;
    (void)scratch;
    for (size_t j = 0; j < m; ++j) {
        u32 lo = q[2 * j];
        u32 hi = q[2 * j + 1];
        size_t first = lo / 64;
        size_t end = hi / 64;
        size_t i = first;
        sums4 sums = {0};

        for (; end - i >= 4; i += 4) {
            ACCUMULATE_FOUR(sums, x + i);
        }
        sums2 pairs = __builtin_shufflevector(sums, sums, 0, 1)
                    + __builtin_shufflevector(sums, sums, 2, 3);
        u32 total = (u32)(pairs[0] + pairs[1]);
        for (; i < end; ++i) {
            total += count_word(x[i]);
        }

        u32 low_bits = lo % 64;
        u32 high_bits = hi % 64;
        if (low_bits)
            total -= count_word(x[first] & ((1ULL << low_bits) - 1));
        if (high_bits)
            total += count_word(x[end] & ((1ULL << high_bits) - 1));
        out[j] = total;
    }
}
