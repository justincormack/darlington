// Caller adapter for the pinned x86-64 ABI. Both callees consume their arguments.
// A representable object array has at most (SIZE_MAX - 24) / 8 live slots.
#include <lean/lean.h>
extern lean_object *l_regular(lean_object *, lean_object *);
extern lean_object *l_target(lean_object *, lean_object *);
static inline lean_object *route(lean_object *limit, lean_object *xs) {
    if (lean_array_capacity(xs)>3*lean_array_size(xs)+32)
        return l_regular(limit,xs);
    return l_target(limit,xs);
}
