#include <stddef.h>
#include <stdlib.h>
int f(const int a[static 4]){ if(!a) abort(); return a[0]; }
__attribute__((nonnull)) int g(const int *a){ if(!a) abort(); return a[0]; }
int h(const int *a){ if(!a) abort(); return a[0]; }
