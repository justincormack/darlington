#include <stdint.h>
#include <stdio.h>
#include <assert.h>
typedef uint64_t W;
extern W step(W *,const W *,const W *,W,W);
int main(void) {
    static W a[4100],b[4100],d[4100];
    unsigned count=0;
    W s=3610;
    for (int n=0;n<=4097;n=n<18?n+1:n==18?100:n==100?4095:n+1) {
        if (n==0) assert(!step(0,0,0,0,0));
        for (int m=0;m<=n;m+=(n>18?127:1))
        for (int alias=0;alias<2;alias++)
        for (int pattern=0;pattern<3;pattern++){
            W expected=0;
            for(int j=0;j<n;j++){
                s=s*6364136223846793005ULL+1;
                a[j]=pattern==0?~0ULL:pattern==1?0:s;
                b[j]=pattern==0?(j==0):s*131;
                __uint128_t v=(__uint128_t)a[j]+(j<m?b[j]:0)+expected;
                d[j]=(W)v; expected=v>>64;
            }
            static W tmp[4100];
            W *out=alias?a:tmp;
            out[n]=13;
            assert(step(out,a,b,n,m)==expected && out[n]==13);
            for(int j=0;j<n;j++) assert(out[j]==d[j]);
            count++;
        }
    }
    printf("%u passed\n",count);
}
