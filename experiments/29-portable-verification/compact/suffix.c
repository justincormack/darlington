// The final suffix is allocated and readable, but temporarily write-protected.
// Any transient write on a tested input faults even if later restored.
#include <sys/mman.h>
#include <unistd.h>
#include <stdint.h>
#include <string.h>
#include <assert.h>

typedef uint64_t U;
typedef struct { U count, sum; } Pair;
extern Pair abi(const U*,U,U*);

int main(void) {
    unsigned page = sysconf(_SC_PAGESIZE);
    char *mem = mmap(NULL, 2*page, PROT_READ|PROT_WRITE,
                     MAP_PRIVATE|MAP_ANONYMOUS,-1,0);
    assert(mem!=MAP_FAILED && page>=512);
    assert(mprotect(mem+page,page,PROT_READ)==0);
    for(int n=0;n<=48;n++) for(int m=0;m<16;m++){
        U x[48],ref[48],sum=0,c=0;
        for(int i=0;i<n;i++){
            int bit=(m>>(i%4))&1;
            x[i]=(UINT64_MAX-2*i-1)|bit;
            if((x[i]&1)==ODD){ ref[c++]=x[i]; sum+=x[i]; }
        }
        U *out=(U*)(mem+page)-c;
        Pair r=abi(x,n,out);
        assert(r.count==c && r.sum==sum && !memcmp(ref,out,c*8));
    }
}
