#include <stdint.h>
#include <stdio.h>
struct C { char *str; };
typedef struct { uint64_t f0; } P;
__attribute__((noinline)) int f(P *u, struct C *c,char *s){ uint64_t a=u->f0; c->str=s; return a==0 && u->f0!=0; }
int main(void){ struct C c={0}; printf("%d\n", f((P*)&c,&c,"x")); }
