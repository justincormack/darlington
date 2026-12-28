#include <stdint.h>
#include <stdio.h>

extern unsigned __int128 caller35(uint64_t, uint64_t);

int main(void) {
    uint64_t v[] = {0, 1, 42, UINT64_MAX};
    for (int i=0; i<4; ++i)
        for (int j=0; j<4; ++j)
            if (caller35(v[i],v[j]) != (unsigned __int128)v[i] + v[j])
                return 1;
    puts("16 native cases passed");
}
