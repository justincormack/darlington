#include <lean/lean.h>
#if __BYTE_ORDER__ != __ORDER_LITTLE_ENDIAN__
#error This experiment uses little-endian word storage
#endif
typedef uint64_t U;
extern U general(const uint8_t *,size_t);
extern U aligned(const uint8_t *,size_t);

#ifdef PROBE
extern int printf(const char *, ...);
#define EVENT(...) printf(__VA_ARGS__)
#else
#define EVENT(...) ((void)0)
#endif

// Exclusive flat storage. Sixteen spare bytes cover up to 15 bytes of
// alignment adjustment and one layout byte at the end, outside the data.
static size_t count(lean_object *a) { return (lean_sarray_size(a)-16)/8; }
static int padded(lean_object *a) {
    return lean_sarray_cptr(a)[lean_sarray_size(a)-1];
}
static uint8_t *data(lean_object *a) {
    uint8_t *p=lean_sarray_cptr(a);
    return padded(a) ? p+(-(uintptr_t)p & 15) : p;
}

lean_object *new_grid(size_t n, uint8_t pad) {
    if (n>(SIZE_MAX-64)/8) __builtin_trap();
    size_t len=n*8+16;
    lean_object *a=lean_alloc_sarray(1,len,len);
    uint8_t *p=lean_sarray_cptr(a);
    __builtin_memset(p,0,len);
    p[len-1]=pad;
    if (pad && (uintptr_t)data(a)%16) __builtin_trap();
    EVENT("base%zu ",(uintptr_t)data(a)%16);
    return a;
}

U grid_read(lean_object *a, size_t i) {
    if (i>=count(a)) __builtin_trap();
    U v;
    __builtin_memcpy(&v,data(a)+i*8,8);
    return v;
}

lean_object *grid_write(lean_object *a,size_t i,U x) {
    size_t n=count(a);
    if (i>=n) __builtin_trap();
    if (!lean_is_exclusive(a)) {
        lean_object *b=new_grid(n,padded(a));
        __builtin_memcpy(data(b),data(a),n*8);
        lean_dec_ref(a);
        a=b;
        EVENT("copy ");
    }
    __builtin_memcpy(data(a)+i*8,&x,8);
    return a;
}

U grid_sum(lean_object *a,size_t i,size_t len) {
    if (i>count(a) || len>count(a)-i) __builtin_trap();
    uint8_t *p=data(a)+i*8;
    // A padded row begins at an even word index. An odd slice cannot use it.
    if (padded(a) ? !(i%2) : !((uintptr_t)p%16)) {
        EVENT("hit%zu ",i);
        return aligned(p,len);
    }
    EVENT("miss%zu ",i);
    return general(p,len);
}

lean_object *drop_grid(lean_object *a) {
    lean_dec_ref(a);
    return lean_io_result_mk_ok(lean_box(0));
}
