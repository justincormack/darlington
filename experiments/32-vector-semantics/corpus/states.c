#include <dlfcn.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

_Alignas(32) uint64_t words[512];
uint32_t q[2], out, scratch[513];
void *entry;
uint64_t result;
__attribute__((noinline)) void stop32(void) { __asm__ volatile("" ::: "memory"); }
int main(int argc,char **argv) {
    if(argc!=6) return 2;
    size_t n=atoi(argv[3]), delta=atoi(argv[4]);
    void *handle=dlopen(argv[1],RTLD_LOCAL|RTLD_NOW);
    if(!handle || !(entry=dlsym(handle,argv[2])))return 3;
    uint64_t seed=atoi(argv[5]);
    for(size_t j=0;j<n;j++) {
        seed^=seed<<13;
        seed^=seed>>7;
        seed^=seed<<17;
        words[j+delta]=seed;
    }
    q[0]=73;
    q[1]=64*n-11;
    stop32();
    if(!strcmp(argv[2],"work")) {
        ((void (*)(const uint64_t *,size_t,const uint32_t *,size_t,uint32_t *,uint32_t *))entry)(
            words+delta,n,q,1,&out,scratch);
        result=out;
    } else result=((uint64_t (*)(const uint64_t *,size_t))entry)(words+delta,n);
    stop32();
    return 0;
}
