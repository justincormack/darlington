#include <stdint.h>
#include <time.h>
#include <stdlib.h>
#include <stdio.h>
typedef uint64_t U;
static U frames[4096][13];
extern U sum35(U *);
static U now(void){
 struct timespec t;
 clock_gettime(CLOCK_MONOTONIC_RAW,&t);
 return t.tv_sec*1000000000ull+t.tv_nsec;
}
int main(int argc,char**argv){
 U s=strtoull(argv[1],0,10);
 for(int i=0;i<4096;i++){
   s=s*6364136223846793005ull+1442695040888963407ull;
   U *f=frames[i];
   f[0]=f[1]=3; f[2]=4; f[3]=(s>>2)|1; f[6]=s>>2;
   if((s>>32)%4==0) f[4]=f[5]=f[8]=~0ull;
   sum35(f);
 }
 U start=now(),sum=0;
 for(int j=0;j<64;j++) for(int i=0;i<4096;i++){
   U *p=frames[i]; U n=sum35(p); sum+=n^p[8+n];
 }
 printf("%lu %lu\n",now()-start,sum);
}
