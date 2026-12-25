#include <string.h>
#include <stdlib.h>
#include <stdio.h>
static size_t nl_fn_1(const unsigned char *p, size_t n){(void)p;return n;}
size_t strlen(const char *s){ if(!s) abort(); return nl_fn_1((const unsigned char*)s, strlen(s)); }
int main(int c,char**v){ (void)c; printf("%zu\n", strlen(v[0])); }
