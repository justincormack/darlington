// The exported wrapper owns both input references. Only that call is timed.
#include <lean/lean.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
typedef lean_object O;
typedef O *(*worker)(O*,O*,O*);
extern O *initialize_Solution(uint8_t);
#include "entries.h"
static uint64_t now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC,&t);
    return t.tv_sec*1000000000ull+t.tv_nsec;
}
static uint64_t next(uint64_t *s) {
    *s ^= *s << 13; *s ^= *s >> 7; *s ^= *s << 17;
    return *s;
}
int main(int argc,char **argv) {
    O *r=initialize_Solution(1);
    if (!lean_io_result_is_ok(r)) return 2;
    lean_dec(r);
    lean_io_mark_end_initialization();
    int id,pattern,shared,spare,rep;
    unsigned n,seed;
    while(scanf("%d %u %u %d %d %d %d",&id,&seed,&n,&pattern,&shared,&spare,&rep)==7) {
        uint64_t *x=malloc((n+1)*8), *y=malloc((n+1)*8);
        uint64_t sum=0,t=seed,ns=0;
        O *f=lean_alloc_array(n,n);
        for(unsigned i=0;i<n;i++) {
            x[i]=next(&t);
            unsigned b=next(&t)%1024;
            int reset=pattern==0?0:pattern==1?b<4:pattern==2?b<512:
                pattern==3?((i+seed)%256<80):pattern==4?1:((i+1)%8<3);
            lean_array_set_core(f,i,lean_box(reset));
            if(reset) sum=0;
            y[i]=(sum+=x[i]);
        }
        size_t cap=0;
        int same=0;
        for(int j=0;j<rep;j++){
            O *a=lean_alloc_array(n,n*(spare?4:1));
            for(unsigned i=0;i<n;i++) lean_array_set_core(a,i,lean_box_uint64(x[i]));
            lean_inc(f);
            if(shared) lean_inc(a);
            uintptr_t addr=(uintptr_t)a;
            uint64_t t0=now();
            O *out=workers[id](a,f,lean_box(0));
            ns+=now()-t0;
            same+=(uintptr_t)out==addr;
            cap=lean_array_capacity(out);
            if(lean_array_size(out)!=n) return 3;
            for(unsigned i=0;i<n;i++) {
                if(lean_unbox_uint64(lean_array_get_core(out,i))!=y[i]) return 4;
                if(shared && lean_unbox_uint64(lean_array_get_core(a,i))!=x[i]) return 5;
            }
            if(shared) lean_dec(a);
            lean_dec(out);
        }
        lean_dec(f); free(x); free(y);
        printf("%d %llu %zu %d\n",id,(unsigned long long)ns,cap,same);
        fflush(stdout);
    }
}
