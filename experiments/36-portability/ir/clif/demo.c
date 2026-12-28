#include <stdint.h>
extern uint64_t step(uint64_t *p, uint64_t n);
int main(void) {
    uint64_t x = 41;
    return step(&x, 50) != 42 || x != 42 || step(&x, 7) != 7 || x != 43;
}
