#include <stdint.h>

typedef uint64_t U;
typedef struct { U count, sum; } Pair;
extern Pair strict(const U *, U, U *);
extern Pair packed(const U *, U, U *);

// SysV x86-64. Fill once, allocate disjoint n-word views for every profile.
// Observe the prefix only. The caller must have AVX2, BMI1/2 and POPCNT.
U runA(int fast, int profile, U seed, int reps) {
    const U n = profile == 1 ? 12 : 32768 + (seed & 31);
    U x[n], out[n];
    for (U i=0; i<n; ++i) {
        seed = 6364136223846793005ull * seed + 1442695040888963407ull;
        U z = seed ^ (seed >> 32);
        x[i] = profile == 2 && (z & 30) ? z | 1 : z;
    }
    Pair (*worker)(const U *,U,U *) = fast ? packed : strict;
    U checksum = 0;
    Pair result = {0,0};
    for (int i=0; i<reps; ++i) {
        result = worker(x,n,out);
        checksum += result.count ^ result.sum;
    }
    return result.count ? checksum ^ out[result.count-1] : checksum;
}
