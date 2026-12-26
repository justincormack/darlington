// Independent caller, oracle and protected end-of-buffer tests. One process per executable.
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <sys/mman.h>
#include <unistd.h>
#ifndef ODD
#define ODD 1
#endif

typedef uint64_t U;
typedef uint32_t W;
typedef struct { U count, sum; } Pair;
#ifdef COMPACT
extern Pair work(const U*, U, U*), abi(const U*, U, U*);
#else
extern void work(const U*, U, const W*, U, W*, W*);
extern void abi(const U*, U, const W*, U, W*, W*);
#endif
static U state;
static U random64(void){
    state ^= state << 13;
    state ^= state >> 7;
    state ^= state << 17;
    return state;
}
static U ns(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (U)t.tv_sec*1000000000+t.tv_nsec;
}

typedef struct { unsigned char *base, *data; size_t size, total; } Buf;
static Buf buffer(size_t size, int layout, size_t align){
    size_t p=sysconf(_SC_PAGESIZE);
    size_t tot=(size/p+4)*p;
    unsigned char *b=mmap(NULL,tot,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS,-1,0);
    if(b==MAP_FAILED) exit(2);
    if(mprotect(b,p,PROT_NONE)||mprotect(b+tot-p,p,PROT_NONE))exit(2);
    memset(b+p,0xa7,tot-2*p);
    return (Buf){b,layout<0?b+tot-p-size:b+p+layout*align,size,tot};
}
static void release(Buf a){
    size_t p=sysconf(_SC_PAGESIZE);
    for(unsigned char *c=a.base+p; c<a.data; ++c)if(*c!=0xa7)exit(11);
    for(unsigned char *c=a.data+a.size;c<a.base+a.total-p;++c)if(*c!=0xa7)exit(12);
    munmap(a.base,a.total);
}
static void readonly(Buf a){
    size_t p=sysconf(_SC_PAGESIZE);
    if(mprotect(a.base+p,a.total-2*p,PROT_READ))exit(2);
}

static void trial(int mode,int k,int n,int m,int layout,int repeat,U seed){
    state=seed;
    Buf X=buffer(8*n,layout,8);
    U *x=(U*)X.data;
    U elapsed=0,first=0;
#ifdef COMPACT
    Buf O=buffer(8*n,layout,8);
    U *out=(U*)O.data,*ref=calloc(n+1,8);
    U count=0,sum=0;
    for(int i=0;i<n;i++){
        U v=random64(),pick=random64()%100;
        int yes=k==0?pick<50:k==1?pick<4:k==2?pick<96:k==3?(i+seed)%128<64:k==4;
        if(!mode && i<2)v=i?UINT64_MAX:0;
        x[i]=(v&~(U)1)|yes;
        if((x[i]%2)==ODD){ref[count++]=x[i]; sum+=x[i];}
    }
    readonly(X);
    U t=ns();
    Pair ans=mode?work(x,n,out):abi(x,n,out);
    first=ns()-t;
    if(ans.count!=count||ans.sum!=sum||memcmp(out,ref,count*8))exit(13);
    if(mode){
        t=ns();
        for(int i=0;i<repeat;i++)ans=work(x,n,out);
        elapsed=ns()-t;
        if(ans.count!=count||ans.sum!=sum||memcmp(out,ref,count*8))exit(14);
    }
#else
    Buf O=buffer(4*m,layout,4),Q=buffer(8*m,layout,4),S=buffer(4*(n+1),layout,4);
    W *out=(W*)O.data,*q=(W*)Q.data,*scratch=(W*)S.data,*ref=calloc(m+1,4);
    W *pref=calloc(64*n+1,4);
    for(int i=0;i<n;i++){
        x[i]=k==4?UINT64_MAX:k==5?0:random64();
        for(int j=0;j<64;j++)pref[64*i+j+1]=pref[64*i+j]+((x[i]>>j)&1);
    }
    W bits=64*n;
    for(int j=0;j<m;j++){
        W a=random64()%(bits+1),b=random64()%(bits+1);
        if(k==1)b=a+random64()%120;
        if(k==2){a&=~63u;b&=~63u;}
        if(k==3&&j%4){a=q[2*(j-1)];b=q[2*j-1];}
        if(b>bits)b=bits;
        if(a>b){W z=a;a=b;b=z;}
        if(j==0){a=0;b=bits;}
        if(j==1){a=b=bits;}
        if(j==2&&n){a=1;b=63;}
        q[2*j]=a;q[2*j+1]=b;
        ref[j]=pref[b]-pref[a];
    }
    readonly(X);readonly(Q);
    U t=ns();
    if(mode)work(x,n,q,m,out,scratch);else abi(x,n,q,m,out,scratch);
    first=ns()-t;
    if(memcmp(out,ref,m*4))exit(15);
    if(mode){
        t=ns();
        for(int i=0;i<repeat;i++)work(x,n,q,m,out,scratch);
        elapsed=ns()-t;
        if(memcmp(out,ref,m*4))exit(16);
    }
    free(pref);release(Q);release(S);
#endif
    free(ref);release(X);release(O);
    if(mode)printf("%d %lu %lu %d\n",k,first,elapsed,repeat);
}
int main(int argc,char **argv){
    if(argc!=3)return 1;
    U seed=strtoul(argv[2],NULL,10);
    if(!strcmp(argv[1],"check")){
        int sizes[]={0,1,2,3,4,5,7,8,9,15,16,17,31,32,33,63,64,65,99,127,128,129,513,2047};
        for(U i=0;i<sizeof sizes/sizeof sizes[0];i++)
            for(int k=0;k<6;k++)for(int o=-1;o<=1;o++)
                trial(0,k,sizes[i],sizes[i]?sizes[i]+3:k,o,1,seed+i);
        trial(0,0,17,0,-1,1,seed);
#ifdef COMPACT
        trial(0,0,131072,0,-1,1,seed);
#else
        trial(0,0,8192,8192,-1,1,seed);
#endif
        return 0;
    }
    int rounds=atoi(argv[1]);
    for(int i=0;i<rounds;i++)for(int j=0;j<4;j++){
        int k=(j+i+seed)%4;
#ifdef COMPACT
        trial(1,k,32768+(seed%31),0,(i+k)%2,4,seed+59*i+k);
#else
        trial(1,k,2048+(seed%31),1024+(seed%7),(i+k)%2,k==1?20:2,seed+59*i+k);
#endif
    }
}
