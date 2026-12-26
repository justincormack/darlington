#include <stddef.h>
#include <stdint.h>

typedef uint64_t u64;

#define CHANGED_BITS(old, new) ((old) ^ (new))
#define DIFF_COUNT(old, new) ((u64)__builtin_popcountll(CHANGED_BITS(old, new)))

static __attribute__((noinline)) u64 diff(u64 old, u64 new)
{
    return DIFF_COUNT(old, new);
}

u64 work(const u64 *x, size_t n)
{
    if (n < 2)
        return 0;

    u64 previous = x[0];
    u64 sum = 0;
    for (size_t i = 1; i < n; ++i) {
        u64 current = x[i];
        sum += diff(previous, current);
        previous = current;
    }
    return sum;
}
