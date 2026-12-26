// Public probe. Named C expansion, vector builtins without an intrinsic wrapper.
typedef char V __attribute__((vector_size(32)));
typedef unsigned long long Q __attribute__((vector_size(32)));
#define LOOK(t, x) __builtin_ia32_pshufb256(t,x)
#define ACC(v) ((Q)__builtin_ia32_psadbw256((v),(V){0}))
Q work(V t, V x, Q prior) {
    return prior + ACC(LOOK(t,x));
}
