#include <stddef.h>
#include <stdint.h>

typedef uint64_t u64;

#define DIFF_COUNT(old, new) ((u64)__builtin_popcountll((old) ^ (new)))

static __attribute__((noinline)) u64 diff(u64 old, u64 new)
{
    return DIFF_COUNT(old, new);
}

u64 work(const u64 *x, size_t n)
{
    if (n < 2)
        return 0;

    u64 previous = x[0];
    u64 sum0 = 0;
    u64 sum1 = 0;
    size_t i = 1;
    for (; i + 1 < n; i += 2) {
        u64 first = x[i];
        sum0 += diff(previous, first);
        u64 second = x[i + 1];
        sum1 += diff(first, second);
        previous = second;
    }
    if (i < n)
        sum0 += diff(previous, x[i]);
    return sum0 + sum1;
}
