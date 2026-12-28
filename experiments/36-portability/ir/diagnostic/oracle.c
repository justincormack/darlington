#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

typedef uint64_t W;
typedef __uint128_t Wide;

extern W adc64(W, W, W, W *);
extern W hi64(W, W);
extern W lz64(W);
extern W mix64(W, W);
extern W words64(W *, const W *, const W *, W, W);

static W lz(W x) {
    W n = 64;
    for (; x; x >>= 1) --n;
    return n;
}

static W state = 0x652d94abea9137;
static W sample(void) {
    state ^= state << 13;
    state ^= state >> 7;
    state ^= state << 17;
    return state;
}

int main(void) {
    W inputs[72] = {0, 1, 2, -1, -2, (W)1 << 63, (W)-1 >> 1, 0xaaaaaaaaaaaaaaaa};
    for (unsigned i = 8; i < 72; ++i) inputs[i] = sample();
    unsigned scalars = 0, loops = 0;
    for (unsigned i = 0; i < 72; ++i) {
        W x = inputs[i];
        assert(lz64(x) == lz(x));
        for (unsigned j = 0; j < 72; ++j) {
            W y = inputs[j], hi = ((Wide)x * y) >> 64;
            assert(hi64(x, y) == hi);
            assert(mix64(x, y) == hi + lz(y));
            for (W c = 0; c < 2; ++c) {
                W out = 17;
                Wide z = (Wide)x + y + c;
                assert(adc64(x, y, c, &out) == (z >> 64) && out == (W)z);
                ++scalars;
            }
        }
    }

    for (W c = 0; c < 2; ++c) {
        assert(words64(NULL, NULL, NULL, 0, c) == c);
        ++loops;
        for (unsigned n = 0; n <= 65; ++n) {
            for (unsigned k = 0; k < 6; ++k) {
                W x[66], y[66], a[66], b[66], dst[66], expect[66];
                W carry = c;
                for (unsigned i = 0; i < 66; ++i) {
                    a[i] = x[i] = k == 0 ? 0 : k <= 3 ? (W)-1 : sample();
                    b[i] = y[i] = k < 2 ? 0 : k == 2 ? i == 0 : k == 3 ? (W)-1 : sample();
                    dst[i] = expect[i] = sample();
                    if (i < n) {
                        Wide z = (Wide)x[i] + y[i] + carry;
                        expect[i] = z;
                        carry = z >> 64;
                    }
                }
                assert(words64(dst, a, b, n, c) == carry);
                assert(!memcmp(dst, expect, sizeof(dst)));
                assert(!memcmp(a, x, sizeof(a)) && !memcmp(b, y, sizeof(b)));
                memcpy(expect + n, x + n, (66 - n) * sizeof(W));
                assert(words64(a, a, b, n, c) == carry);
                assert(!memcmp(a, expect, sizeof(a)) && !memcmp(b, y, sizeof(b)));
                loops += 2;
            }
        }
    }
    printf("ok adc=%u hi=5184 lz=72 mix=5184 words=%u\n", scalars, loops);
}
