#include <lean/lean.h>
#if __BYTE_ORDER__ != __ORDER_LITTLE_ENDIAN__
#error Requires little-endian words
#endif

lean_object *dispose(lean_object *x) {
    lean_dec(x);
    return lean_io_result_mk_ok(lean_box(0));
}

static size_t offset(lean_object *xs, lean_object *i) {
    if (!lean_is_scalar(i) || lean_unbox(i)>=lean_sarray_size(xs)/8) __builtin_trap();
    return 8*lean_unbox(i);
}

uint64_t read_word(lean_object *xs, lean_object *i) {
    uint64_t x;
    __builtin_memcpy(&x, lean_sarray_cptr(xs)+offset(xs,i), 8);
    return x;
}

lean_object *write_word(lean_object *xs, lean_object *i, uint64_t x) {
    size_t j = offset(xs,i);
    xs = lean_sarray_ensure_exclusive(xs);
    __builtin_memcpy(lean_sarray_cptr(xs)+j, &x, 8);
    return xs;
}

lean_object *append_word(lean_object *xs, uint64_t x) {
    size_t j = lean_sarray_size(xs);
    if (!lean_is_exclusive(xs) || lean_sarray_capacity(xs)-j<8) __builtin_trap();
    lean_sarray_set_size(xs,j+8);
    __builtin_memcpy(lean_sarray_cptr(xs)+j,&x,8);
    return xs;
}
