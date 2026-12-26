// Debugger exercise. Native runs independently check ABI and buffers.
#include <stdint.h>
#include <dlfcn.h>
typedef uint64_t U;
typedef uint32_t W;
typedef struct { U count, sum; } Pair;
void *entry;
U xs[75],ys[75];
W q[2] = { 73, 75*64-13 }, result;
__attribute__((noinline)) void loaded(void) { __asm__ volatile("" ::: "memory"); }
int main(int argc,char **argv) {
  void *so=dlopen(argv[1], RTLD_NOW|RTLD_LOCAL);
  if (!so || !(entry=dlsym(so,"work"))) return 2;
  U state=330159;
  for(int i=0;i<75;i++){
    state ^= state<<13; state ^= state>>7; state ^= state<<17;
    xs[i]=state;
  }
  loaded();
  if(*argv[2]=='B') ((void(*)(U*,U,W*,U,W*,W*))entry)(xs,75,q,1,&result,0);
  if(*argv[2]=='C') ((Pair(*)(U*,U,U*))entry)(xs,75,ys);
  if(*argv[2]=='T') ((U(*)(U*,U))entry)(xs,75);
}
