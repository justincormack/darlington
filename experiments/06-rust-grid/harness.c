// The C and Rust entries all accept (payload pointer, word count).
#include <assert.h>
#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
typedef uint64_t U;
typedef U (*kernel)(const uint8_t *, size_t);
extern U general(const uint8_t *,size_t), aligned(const uint8_t *,size_t);
extern U rust_words(const uint8_t *,size_t), rust_bytes(const uint8_t *,size_t);

static U now(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC,&ts);
    return ts.tv_sec*1000000000ULL+ts.tv_nsec;
}

int main(void) {
    kernel functions[] = {general,aligned,rust_words,rust_bytes,general};
    // Allocated storage receives each word via memcpy from a live u64.
    uint8_t *base = aligned_alloc(64,8*1048576+64);
    assert(base);
    size_t n,off,reuse;
    unsigned index;
    while (scanf("%zu %zu %zu %u",&n,&off,&reuse,&index)==4) {
        assert(n>0 && n<=1048576 && off<=8 && index<5 && reuse);
        uint8_t *p=base+off;
        assert(index!=1 || (uintptr_t)p%16==0);
        assert(index!=2 || (uintptr_t)p%_Alignof(U)==0);
        size_t stride=(n*8+8+63)&~(size_t)63;
        size_t rows=n<65536 ? 65536/n : 1;
        assert(rows*stride<=8*1048576+64);
        U expected=0,x=42;
        kernel f=functions[index];
        for (size_t row=0;row<rows;row++) {
            U row_sum=0;
            for (size_t i=0;i<n;i++) {
                x=x*6364136223846793005ULL+1442695040888963407ULL;
                memcpy(p+row*stride+i*8,&x,8);
                row_sum+=x;
            }
            assert(f(p+row*stride,n)==row_sum);
            expected+=row_sum;
        }
        U sum=0,t=now();
        for (size_t row=0;row<rows;row++)
            for (size_t i=0;i<reuse;i++) sum+=f(p+row*stride,n);
        U elapsed=now()-t;
        assert(sum==expected*reuse);
        size_t calls=rows*reuse;
        printf("%zu %zu %llu %llu\n",(uintptr_t)p%64,calls,
               (unsigned long long)elapsed,(unsigned long long)sum);
        fflush(stdout);
    }
    free(base);
}
