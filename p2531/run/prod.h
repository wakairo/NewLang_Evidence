#ifndef PROD_H
#define PROD_H
#include <stddef.h>
#include <stdint.h>
#define len 12345 /* a macro of the product, with a name that Pank also uses */
#define text(x) #x
typedef struct List { char data[64]; size_t used; } List;
int list_put(List *l, const char *s, size_t n);
size_t list_used(const List *l);
void sort4(int *v);
unsigned sum(const unsigned char *p, size_t n);
void move(unsigned char *to, size_t to_n, const unsigned char *from, size_t n);
void maybe(const uint32_t *p, size_t n, _Bool *out);
void bump(int *x, const int *by);
int is_big(uint64_t v);
long long tick(void);
#endif
