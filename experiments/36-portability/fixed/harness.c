// Binary request and response, little-endian. All computation is external.
#include "api.h"
#include <stdio.h>
#include <string.h>
#include <assert.h>

V vmadd(const V *);
uint64_t add_into(const V *, uint64_t *, uint64_t);
typedef struct { V p[4]; uint64_t cap, out[2]; } request;
typedef struct {
    uint64_t len, cmp;
    V add, sub, mul, madd, horner;
    uint64_t status[3], polyout[2], sumout[2];
    V inplace[4];
} reply;
_Static_assert(sizeof(V)==16 && _Alignof(V)==8, "pair ABI");
_Static_assert(sizeof(request)==88 && sizeof(reply)==216, "wire ABI");

int main(void) {
    request q;
    while (fread(&q, sizeof q, 1, stdin)==1) {
        reply r;
        memcpy(r.polyout, q.out, 16);
        memcpy(r.sumout, q.out, 16);
        memcpy(r.inplace, q.p, sizeof q.p);
        r.len=vlen(q.p);
        r.cmp=vcmp(q.p);
        r.add=vadd(q.p);
        r.sub=vsub(q.p);
        r.mul=vmul(q.p);
        r.madd=vmadd(q.p);
        r.horner=poly(q.p);
        r.status[0]=client(q.p, r.polyout, q.cap);
        r.status[1]=add_into(q.p, r.sumout, q.cap);
        assert(!memcmp(r.inplace, q.p, sizeof q.p));
        r.status[2]=add_into(r.inplace, (uint64_t *)r.inplace, q.cap);
        if (fwrite(&r, sizeof r, 1, stdout)!=1) return 1;
    }
    return ferror(stdin) || fflush(stdout);
}
