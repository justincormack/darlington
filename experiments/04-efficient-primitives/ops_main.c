#include <lean/lean.h>
extern int printf(const char *, ...);
extern void abort(void);
struct timespec { long tv_sec, tv_nsec; };
extern int clock_gettime(int, struct timespec *);
#define CLOCK_MONOTONIC 1
typedef uint64_t U;
typedef __uint128_t W;
#define SCALARS(F) F(rot_fix) F(rot_lib) F(rot_c) F(rot_const) F(rot_const_lib) F(const_c) \
    F(clz_lib) F(clz_spec) F(clz_fix) F(clz_c) F(pop_lib) F(pop_spec) F(pop_fix) F(pop_c) \
    F(sat_spec) F(sat_fix) F(sat_c)
#define DECL(f) U f(U,U);
SCALARS(DECL)
W product(U,U);
lean_object *wide_spec(U,U), *wide_fix(U,U), *wide_c(U,U);

static inline W unpack(lean_object *p) {
    W r = (W)lean_ctor_get_uint64(p,8)<<64 | lean_ctor_get_uint64(p,0);
    lean_dec_ref(p);
    return r;
}
#define CHECK(expr) if (!(expr)) { printf("failed %s\n", #expr); abort(); }
static void check(U x, U y) {
    U k = y%64, rot = k ? (x<<k | x>>(64-k)) : x, c = x<<13 | x>>51;
    U pop = 0, clz = 64;
    for (int j=0;j<64;j++) if ((x>>j)&1) { pop++; clz = 63-j; }
    W p = (W)x*y;
    U sat = y > UINT64_MAX-x ? UINT64_MAX : x+y;
    CHECK(rot_fix(x,y)==rot && rot_lib(x,y)==rot && rot_c(x,y)==rot)
    CHECK(rot_const(x,y)==c && rot_const_lib(x,y)==c && const_c(x,y)==c)
    CHECK(pop_lib(x,y)==pop && pop_spec(x,y)==pop && pop_fix(x,y)==pop && pop_c(x,y)==pop)
    CHECK(clz_lib(x,y)==clz && clz_spec(x,y)==clz && clz_fix(x,y)==clz && clz_c(x,y)==clz)
    CHECK(sat_spec(x,y)==sat && sat_fix(x,y)==sat && sat_c(x,y)==sat)
    CHECK(unpack(wide_spec(x,y))==p && unpack(wide_fix(x,y))==p && unpack(wide_c(x,y))==p && product(x,y)==p)
}
static U now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec*1000000000ULL+t.tv_nsec;
}
enum { N=8192 };
static U xs[N], ys[N], state=187;
static U next(void) { return state=state*6364136223846793005ULL+1442695040888963407ULL; }
#define LOOP(name,expr,count) static void time_##name(void) { \
    U h=0, start=now(); \
    for (int j=0;j<count;j++) for (int i=0;i<N;i++) { \
        W z=(expr); h+=(U)z ^ (U)(z>>64); } \
    printf(#name ",%d,%llu,%llu\n",N*count,(unsigned long long)(now()-start),(unsigned long long)h); }
#define TIME(f) LOOP(f,f(xs[i],ys[i]),(f==pop_lib ? 1 : 8))
SCALARS(TIME)
LOOP(wide_fix,unpack(wide_fix(xs[i],ys[i])),8)
LOOP(wide_spec,unpack(wide_spec(xs[i],ys[i])),8)
LOOP(wide_c,unpack(wide_c(xs[i],ys[i])),8)
LOOP(product,product(xs[i],ys[i]),8)
#define ENTRY(f) time_##f,
lean_object *run_ops(void) {
    U edges[]={0,1,2,63,64,65,UINT64_MAX-1,UINT64_MAX,0xaaaaaaaaaaaaaaaaULL,0xffffffff};
    for (int i=0;i<10;i++) for (int j=0;j<10;j++) check(edges[i],edges[j]);
    for (int i=0;i<64;i++) for (int j=-1;j<=1;j++) check((1ULL<<i)+j,i);
    for (int i=0;i<N;i++) { xs[i]=next(); xs[i]^=xs[i]>>32; ys[i]=next() ^ (xs[i]>>32); check(xs[i],ys[i]); }
    void (*jobs[])(void)={SCALARS(ENTRY) ENTRY(wide_spec) ENTRY(wide_fix) ENTRY(wide_c) ENTRY(product)};
    for (int r=0;r<14;r++) for (int i=sizeof(jobs)/sizeof(*jobs);i>0;i--) {
        int j=next()%i;
        void (*f)(void)=jobs[j];
        jobs[j]=jobs[i-1]; jobs[i-1]=f;
        printf("%d,",r); f();
    }
    return lean_io_result_mk_ok(lean_box(0));
}
