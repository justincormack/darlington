// Appended to Experiment 27 driver.c, with work bound at runtime.
// Replay its tests, then its whole-call timings in the 31 round protocol.
#include <dlfcn.h>
#include <assert.h>
typedef void (*fn)(const U*, U, const W*, U, W*, W*);
fn target;
static fn load(const char *name) {
    void *h = dlopen(name, RTLD_LOCAL | RTLD_NOW);
    if (!h) { fprintf(stderr, "%s\n", dlerror()); exit(2); }
    fn p = (fn)dlsym(h, "work");
    assert(p);
    return p;
}

static void check(fn p) {
    char arg[32];
    snprintf(arg,sizeof arg,"%u",SEED);
    char *argv[]={"driver","check",arg};
    work=target=p;
    assert(!public_tests(3,argv));
    for(int n=0;n<=80;n++)for(int o=-1;o<=2;o++)
        trial(0,(n+o+7)%6,n,5+n%33,o,1,SEED+911+n*17);
    for(int k=0;k<6;k++){
        trial(0,k,0,8192,-1,1,SEED+981+k);
        trial(0,k,1,8192,2,1,SEED+1001+k);
        trial(0,k,8191,8191,-1,1,SEED+1030+k);
        trial(0,k,8192,0,3,1,SEED+1050+k);
    }
    printf("%u\n",24*6*3+2+81*4+6*4);
}
static int round_id;
static U timed(fn p,int k) {
    work=p;
    U seed=SEED+59*round_id+k;
    // trial validates and warms before timing. It returns elapsed ns here.
    trial(1,k,2048+SEED%31,1024+SEED%7,(round_id+k)%2,k==1?20:2,seed);return last_ns;
}
int main(int argc,char **argv){
    assert(argc>=4);
    if(!strcmp(argv[1],"test")){check(load(argv[3]));return 0;}
    unsigned count=argc-3;
    fn w[count];
    for(unsigned i=0;i<count;i++){
        w[i]=load(argv[i+3]);
        printf("%lx ",(U)w[i]);
    }
    puts("");fflush(stdout);
    int k;
    while(scanf("%d",&k)==1){
        round_id=0;
        for(unsigned i=0;i<count;i++)timed(w[i],k);
        printf("%d %d %d\n",k==1?20:2,2048+SEED%31,1024+SEED%7);
        fflush(stdout);
        int more;
        while(scanf("%d",&more)==1 && more){
            round_id++;
            for(unsigned i=0;i<count;i++){
                unsigned id;
                assert(scanf("%u",&id)==1 && id<count);
                printf("%lu ",timed(w[id],k));
            }
            puts("");fflush(stdout);
        }
    }
}
