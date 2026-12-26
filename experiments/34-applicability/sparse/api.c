#include <lean/lean.h>
#include <stdlib.h>
extern lean_object *initialize_Batch(uint8_t);
extern lean_object *batch34(uint8_t, uint8_t, uint64_t, uint32_t);

void initB(void) {
    static int init = 0;
    if (init) return;
    init = 1;
    lean_object *res = initialize_Batch(1);
    lean_io_mark_end_initialization();
    if (lean_io_result_is_error(res)) abort();
    lean_dec_ref(res);
}

uint64_t runB(int fast, int profile, uint64_t seed, int reps) {
    if ((unsigned)fast > 1 || (unsigned)profile > 3 || reps < 1) abort();
    lean_object *res = batch34(fast, profile, seed, reps);
    if (lean_io_result_is_error(res)) abort();
    uint64_t x = lean_unbox_uint64(lean_io_result_get_value(res));
    lean_dec_ref(res);
    return x;
}
