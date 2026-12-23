#include <stdio.h>
#include <stddef.h>
struct A { unsigned char e[3]; };
__attribute__((noinline)) static void f(struct A *a, size_t x) {
    unsigned char *p = (unsigned char *)a;
    if (x == 2) p[x] = 0;
}
int main(void) {
    struct A a = {{4, 5, 6}};
    f(&a, 2);
    printf("%d\n", a.e[2]);   /* 0 */
    return 0;
}
