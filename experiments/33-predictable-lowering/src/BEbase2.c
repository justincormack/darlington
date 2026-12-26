#include <stddef.h>
#include <stdint.h>

typedef uint64_t u64;
typedef uint32_t u32;
typedef char bytes32 __attribute__((vector_size(32)));
typedef unsigned short halves16 __attribute__((vector_size(32)));
typedef u64 words4 __attribute__((vector_size(32)));

#define NIBBLE_COUNTS 0,1,1,2,1,2,2,3,1,2,2,3,2,3,3,4
#define LOOKUP(table, indices) __builtin_ia32_pshufb256((table), (indices))
#define BYTE_SUMS(counts) \
    ((words4)__builtin_ia32_psadbw256((counts), (bytes32){0}))
#define SCALAR_COUNT(word) ((u32)__builtin_popcountll(word))

static __attribute__((noinline)) u32 count_word(u64 word)
{
    return SCALAR_COUNT(word);
}

void work(const u64 *x, size_t n, const u32 *q, size_t m,
          u32 *out, u32 *scratch)
{
    (void)n;
    (void)scratch;
    const bytes32 table = {NIBBLE_COUNTS, NIBBLE_COUNTS};

    for (size_t j = 0; j < m; ++j) {
        const u32 lo = q[2 * j];
        const u32 hi = q[2 * j + 1];
        const size_t first = lo >> 6;
        const size_t end = hi >> 6;
        size_t i = first;
        words4 sums = {0};

        for (; end - i >= 4; i += 4) {
            bytes32 data;
            __builtin_memcpy(&data, x + i, sizeof data);
            const bytes32 low = data & 15;
            const bytes32 high = (bytes32)((halves16)data >> 4) & 15;
            const bytes32 counts = LOOKUP(table, low) + LOOKUP(table, high);
            sums += BYTE_SUMS(counts);
        }

        u32 total = (u32)(sums[0] + sums[1] + sums[2] + sums[3]);
        for (; i < end; ++i)
            total += count_word(x[i]);

        /* Unsigned subtraction may wrap until the high prefix is added. */
        if (lo & 63)
            total -= count_word(x[first] & (((u64)1 << (lo & 63)) - 1));
        if (hi & 63)
            total += count_word(x[end] & (((u64)1 << (hi & 63)) - 1));
        out[j] = total;
    }
}
