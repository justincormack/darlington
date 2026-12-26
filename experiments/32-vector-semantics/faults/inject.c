// Launch precisely one group from an admissible header, even if unreachable
// from this worker's entry. GDB stops the experiment at its first branch.
#include <assert.h>
#include <dlfcn.h>
#include <stdint.h>
#include <sys/mman.h>
#include <stdlib.h>

uint64_t *x;
void *entry;
const uint32_t mask = 0x0f0f0f0f;
const unsigned char table[] = {0,1,1,2,1,2,2,3,1,2,2,3,2,3,3,4};
const uint64_t acc[] = {0xffffffff, -0xffffffffULL, 0, 0};

__attribute__((noinline)) void loaded(void) { __asm__ volatile("" ::: "memory"); }
void launch(const uint64_t *, void *);

int main(int argc, char **argv) {
    assert(argc == 2);
    void *p = dlopen(argv[1], RTLD_NOW|RTLD_LOCAL);
    assert(p && (entry=dlsym(p,"worker")));
    char *base = mmap(0,8192,PROT_NONE,MAP_PRIVATE|MAP_ANONYMOUS,-1,0);
    assert(base != MAP_FAILED && !mprotect(base,4096,PROT_READ|PROT_WRITE));
    x = (uint64_t *)(base+4096) - 17;
    // E31 native.c SplitMix stream for seed 320031, n=17 and pattern 0.
    uint64_t state = 320031 + 17*256;
    for (int i=0; i<17; ++i) {
        uint64_t v = (state += UINT64_C(0x9e3779b97f4a7c15));
        v = (v ^ (v >> 30)) * UINT64_C(0xbf58476d1ce4e5b9);
        v = (v ^ (v >> 27)) * UINT64_C(0x94d049bb133111eb);
        x[i] = v ^ (v >> 31);
    }
    assert(!mprotect(base,4096,PROT_READ));
    loaded();
    launch(x, (char *)entry+0x60);
    abort();
}
