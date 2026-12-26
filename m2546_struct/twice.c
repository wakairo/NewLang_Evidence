/* 番地を数の欄に持つ struct を、数として写すと、二重に解放する */
#include <stdint.h>
#include <stdlib.h>
struct up { size_t n; uint64_t p; };
int main(void) { struct up s[2] = {{4, (uint64_t)(uintptr_t)malloc(4)}, {0, 0}}; s[1] = s[0]; for (int i = 0; i < 2; i++) free((void *)(uintptr_t)s[i].p); }
