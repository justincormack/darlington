#include <lean/lean.h>
typedef uint64_t U;
U rot_c(U x, U y) { return __builtin_rotateleft64(x, y); }
U const_c(U x, U y) { return __builtin_rotateleft64(x, 13); }
U clz_c(U x, U y) { return x ? __builtin_clzll(x) : 64; }
U pop_c(U x, U y) { return __builtin_popcountll(x); }
U sat_c(U x, U y) {
    U z;
    return __builtin_add_overflow(x, y, &z) ? UINT64_MAX : z;
}
__uint128_t product(U x, U y) { return (__uint128_t)x*y; }
lean_object *wide_c(U x, U y) {
    __uint128_t p = product(x, y);
    lean_object *r = lean_alloc_ctor(0, 0, 16);
    lean_ctor_set_uint64(r, 0, p);
    lean_ctor_set_uint64(r, 8, p >> 64);
    return r;
}
