#if defined(__GNUC__) && !defined(__clang__) && ((__GNUC__ == 12 && __GNUC_MINOR__ < 5) || (__GNUC__ == 13 && __GNUC_MINOR__ < 4) || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#pragma GCC optimize ("no-ipa-modref")
#endif
#include <stdio.h>
#include <stddef.h>
struct A { unsigned char e[3]; };
__attribute__((noinline)) static void f(struct A *a, size_t x) {
    unsigned char *p = a->e;
    if (x == 2) p[x] = 0;
}
int main(void) {
    struct A a = {{4, 5, 6}};
    f(&a, 2);
    printf("%d\n", a.e[2]);   /* 0 */
    return 0;
}
