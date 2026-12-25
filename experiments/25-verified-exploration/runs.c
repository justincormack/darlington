#include <lean/lean.h>
#include <time.h>
#include <stdio.h>
#include <stdlib.h>
typedef lean_object O;
typedef O *(*worker)(O*,O*);
extern O *initialize_Solution(uint8_t);
#include "entries.h"
static uint64_t now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC,&t);
    return t.tv_sec*1000000000ull+t.tv_nsec;
}
int main(void) {
    O *r=initialize_Solution(1);
    if(!lean_io_result_is_ok(r)) return 2;
    lean_dec(r);
    lean_io_mark_end_initialization();
    int id,n,lim,shared,extra,rep;
    unsigned seed;
    while(scanf("%d %u %d %d %d %d %d",&id,&seed,&n,&lim,&shared,&extra,&rep)==7){
        uint64_t ns=0;
        size_t count=0,cap=0;
        uint32_t *x=malloc((n+1)*4);
        for(int i=0;i<n;i++) x[i]=seed+(lim==1?i%3:i<9?i:lim==7?i/3:42);
        for(int t=0;t<rep;t++){
            O *a=lean_alloc_array(n,extra?3*n+extra:n);
            for(int i=0;i<n;i++)lean_array_set_core(a,i,lean_box_uint32(x[i]));
            if(shared)lean_inc(a);
            uint64_t start=now();
            O *out=workers[id](lean_box(lim),a);
            ns+=now()-start;
            cap=lean_array_capacity(out);
            count=lean_array_size(out);
            size_t k=0;
            for(int i=0,j;i<n;i=j){
                for(j=i+1;j<n && j-i<lim && x[j]==x[i];j++);
                if(k>=count)return 3;
                O *v=lean_array_get_core(out,k++);
                if(lean_unbox_uint32(lean_ctor_get(v,0))!=x[i]||lean_unbox(lean_ctor_get(v,1))!=j-i)return 4;
            }
            if(k!=count)return 5;
            if(shared){
                for(int i=0;i<n;i++)if(lean_unbox_uint32(lean_array_get_core(a,i))!=x[i])return 6;
                lean_dec(a);
            }
            lean_dec(out);
        }
        free(x);
        printf("%d %llu %zu %zu\n",id,(unsigned long long)ns,cap,count);
    }
}
