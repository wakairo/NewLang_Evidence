#include <stdint.h>
#include <stdio.h>
/* what a generated body looks like with u32 and u64 spans over the same bytes */
__attribute__((noinline)) static uint32_t f(uint32_t *a, uint64_t *b){ *a = 1; *b = 0; return *a; }
int main(void){ union { uint64_t w; uint32_t h[2]; } u = {0}; printf("u32/u64 overlap reads %u, memory holds %u\n", f((uint32_t*)&u, (uint64_t*)&u), u.h[0]); }
