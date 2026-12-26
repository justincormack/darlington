void witness(void) {
#ifdef COMPACT
    U xs[32], out[32];
    for(int n=4;n<=32;n*=8)for(int mask=0;mask<16;mask++){
        for(int i=0;i<n;i++)xs[i]=~(2ULL*i+1)|(((mask+i/4)>>(i%4))&1);
        Pair w=abi(xs,n,out);
        if(w.count>32) exit(18);
        printf("%lu %lu", w.count,w.sum);
        for(U i=0;i<w.count;i++)printf(" %lu",out[i]);
        puts("");
    }
#else
    U xs[]={0xabad1dea55aa79abULL};
    W q[4290],out[2145],pref[2]={72,73};
    int m=0;
    for(int i=0;i<=64;i++)for(int j=i;j<=64;j++){q[2*m]=i;q[2*m+1]=j;m++;}
    abi(xs,1,q,m,out,pref);
    for(int i=0;i<m;i++)printf("%u\n",out[i]);
#endif
}
