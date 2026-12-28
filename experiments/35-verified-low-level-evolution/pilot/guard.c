#include <stdint.h>
#include <string.h>
#include <sys/mman.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
extern uint64_t invoke35(uint64_t *);
int main(void) {
    long n = sysconf(_SC_PAGESIZE);
    unsigned char *base = mmap(NULL,3*n,PROT_NONE,MAP_ANONYMOUS|MAP_PRIVATE,-1,0);
    if(base==MAP_FAILED || mprotect(base+n,n,PROT_READ|PROT_WRITE)) return 3;
    uint64_t buf[14], copy[14];
    while(fread(buf+1,8,13,stdin)==13){
        for(int side=0;side<2;side++){
            unsigned char *p=base+n+(side ? n-104 : 0);
            memset(base+n,0xab,n);
            memcpy(p,buf+1,104);
            copy[0]=invoke35((uint64_t*)p);
            memcpy(copy+1,p,104);
            for(long i=0;i<n;i++){
                unsigned char *q=base+n+i;
                if((q<p || q>=p+104)&&*q!=0xab) return 4;
            }
            if(fwrite(copy,8,14,stdout)!=14) return 2;
        }
    }
    return ferror(stdin)!=0;
}
