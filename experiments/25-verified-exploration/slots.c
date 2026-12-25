// Separate probe build. Reservation sites instrumented in generated C.
#include <lean/lean.h>
#include <stdio.h>
static size_t slots,detach,growth,active;
void start(void){ slots=detach=growth=0; active=1; }
void stop(void){ active=0; printf("%zu %zu %zu ",slots,detach,growth); }
lean_object *reserve25(lean_object *n){
    if(active)slots+=lean_unbox(n);
    return lean_mk_empty_array_with_capacity(n);
}
lean_object *__real_lean_copy_expand_array_nonlinear(lean_object *,bool);
lean_object *__wrap_lean_copy_expand_array_nonlinear(lean_object *a,bool expand){
    lean_object *r=__real_lean_copy_expand_array_nonlinear(a,expand);
    if(active){slots+=lean_array_capacity(r);detach++;}
    return r;
}
lean_object *__real_lean_array_push(lean_object *,lean_object *);
lean_object *__wrap_lean_array_push(lean_object *a,lean_object *x){
    int grow=lean_array_size(a)==lean_array_capacity(a);
    lean_object *r=__real_lean_array_push(a,x);
    if(active && grow){slots+=lean_array_capacity(r);growth++;}
    return r;
}
