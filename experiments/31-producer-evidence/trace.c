// Exercise the actual linked worker in a fresh process under GDB.
#include <dlfcn.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

uint64_t xs[75];
uint32_t index_out[76];
void *entry31;

__attribute__((noinline)) void loaded31(void) {
  __asm__ volatile("" ::: "memory");
}

int main(int argc, char **argv) {
  static const size_t sizes[] = {0, 2, 17, 34, 75};
  if (argc != 4) return 1;
  void *module = dlopen(argv[1], RTLD_NOW | RTLD_LOCAL);
  if (!module || !(entry31 = dlsym(module, "worker"))) return 2;
  const int bitmap = strcmp(argv[2], "bitmap") == 0;
  uint64_t state = strtoul(argv[3], NULL, 10) + 31;
  loaded31();
  for (size_t j = 0; j < sizeof sizes / sizeof sizes[0]; ++j) {
    for (size_t i = 0; i < sizes[j]; ++i) {
      state ^= state << 13;
      state ^= state >> 7;
      state ^= state << 17;
      xs[i] = state;
    }
    memset(index_out, 0xa5, sizeof index_out);
    if (bitmap) {
      ((void (*)(const uint64_t*, size_t, uint32_t*))entry31)(xs, sizes[j], index_out);
    } else {
      ((uint64_t (*)(const uint64_t*, size_t))entry31)(xs, sizes[j]);
    }
  }
  return 0;
}
