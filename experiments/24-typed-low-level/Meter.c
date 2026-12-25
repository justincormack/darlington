// Link-time probes for the pinned single-threaded Lean runtime.
// The generated translation units including imported helpers stay unchanged.
#include <lean/lean.h>
extern int dprintf(int,const char *,...);

static size_t detaches, slots, growths, moved, pushes, bad, nesting;
static int active;

lean_object *__real_lean_copy_expand_array_nonlinear(lean_object *, bool);
lean_object *__real_lean_array_push(lean_object *, lean_object *);

lean_object *__wrap_lean_copy_expand_array_nonlinear(lean_object *a, bool grow) {
    if (active && !nesting) {
        detaches++;
        slots += lean_array_size(a);
    }
    return __real_lean_copy_expand_array_nonlinear(a,grow);
}

lean_object *__wrap_lean_array_push(lean_object *a, lean_object *v) {
    size_t n=lean_array_size(a), k=lean_array_capacity(a);
    int shared=!lean_is_exclusive(a);
    int grow=shared ? k<=2*n : k<=n;
    nesting++;
    lean_object *b=__real_lean_array_push(a,v);
    nesting--;
    if (active) {
        pushes++;
        bad += lean_array_capacity(b)!=(grow ? 2*k+2 : k) || lean_array_size(b)!=n+1;
        if (shared) { detaches++; slots+=n; }
        if (grow) { growths++; moved+=n; }
    }
    return b;
}

void start_meter(void) {
    slots=detaches=growths=moved=pushes=bad=0;
    active=1;
}

void end_meter(lean_object *out) {
    active=0;
    dprintf(2,"%zu %zu %zu %zu %zu %zu %zu %zu\n",
        lean_array_size(out),lean_array_capacity(out),detaches,slots,growths,moved,pushes,bad);
}
