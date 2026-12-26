#include "out.h"
#include <stdio.h>
int main(int c, char **v) { _Alignas(16) static unsigned char m[64]; int d = v[1][0]-'0'; uint64_t *a = (uint64_t *)(void *)m, *b = (uint64_t *)(void *)(m + d); printf("ずれ%d: 戻り %zu\n", d, go(a, 3, b, 3)); return 0; }
