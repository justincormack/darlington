// Diagnostic build only. Capture each result after the resource sample.
// Fixed-width little-endian fields on the pinned x86-64 host.
#include <lean/lean.h>
extern void *fopen(const char *, const char *);
extern size_t fwrite(const void *,size_t,size_t,void *);
extern void abort(void);
static void *file;
static uint32_t words[32768];
static size_t pos;

static void emit(uint32_t w) {
    if (pos>=32768) abort();
    words[pos++]=w;
}
static void dump(lean_object *a) {
    size_t n=lean_array_size(a);
    emit(n);
    for (size_t i=0;i<n;i++) emit(lean_unbox_uint32(lean_array_get_core(a,i)));
}
void capture(lean_object *v) {
    if (!file) file=fopen("exact.bin","wb");
    if (!file) abort();
    pos=0;
#ifdef RUNS
    size_t n=lean_array_size(v);
    emit(n);
    for (size_t i=0;i<n;i++) {
        lean_object *p=lean_array_get_core(v,i);
        emit(lean_unbox_uint32(lean_ctor_get(p,0)));
        size_t len=lean_unbox(lean_ctor_get(p,1));
        if (len>0xffffffffULL) abort();
        emit(len);
    }
#else
    lean_object *r=lean_ctor_get(v,0), *snap=lean_ctor_get(v,1);
    dump(lean_ctor_get(r,0));
    emit(lean_unbox_uint32(lean_ctor_get(r,1)));
    emit(lean_obj_tag(snap));
    if (lean_obj_tag(snap)) dump(lean_ctor_get(snap,0));
#endif
    if (fwrite(words,sizeof(uint32_t),pos,file)!=pos) abort();
}
