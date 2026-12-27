#include "model.h"
int main(void)
{
  for(int k = 1; k <= 4096; k += k < 300 ? 1 : 211) { uint32_t *a = malloc((size_t)k * 4); for(int i = 0; i < k; i++) a[i] = rnd(4) ? rnd(0xffffffffu) : rnd(2) ? 0 : 0xffffffffu; t(a, k); free(a); }
  uint32_t *a = calloc(4096, 4); t(a, 4096); FILE *f = fopen("/dev/full", "w"); CHECK(f); setvbuf(f, NULL, _IONBF, 0); CHECK(write_table(f, a, 4096) == -1);
  fail_malloc = 1; int r = write_table(f, a, 5); fail_malloc = 0; CHECK(r == -1); fclose(f); free(a); puts("hidden tests passed");
}
