#include "prod.h"
#include <assert.h>
#include <string.h>
int list_put(List *l, const char *s, size_t n) {
  assert(s); if (n > sizeof l->data - l->used) return -1;
  memcpy(l->data + l->used, s, n); l->used += n; return 0; }
size_t list_used(const List *l) { return l->used; }
void sort4(int *v) { for (int i = 0; i < 4; ++i) for (int j = 0; j < 3; ++j)
  if (v[j] > v[j + 1]) { int t = v[j]; v[j] = v[j + 1]; v[j + 1] = t; } }
unsigned sum(const unsigned char *p, size_t n) { assert(p); unsigned s = 0; while (n--) s += *p++; return s; }
void move(unsigned char *to, size_t to_n, const unsigned char *from, size_t n) {
  assert(to && from); memcpy(to, from, n < to_n ? n : to_n); }
void maybe(const uint32_t *p, size_t n, _Bool *out) { *out = !p && !n; if (p) assert((uintptr_t)p % 4 == 0); }
void bump(int *x, const int *by) { *x += *by; }
int is_big(uint64_t v) { return v > UINT32_MAX ? 7 : 0; }
static long long ticks; long long tick(void) { return ++ticks; }
