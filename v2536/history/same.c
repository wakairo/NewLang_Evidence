/* 移したPankの各版と、その時のCの該当部分を、乱数で比べる */
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include "all.h"
static unsigned long long x = 88172645463325252ull; static unsigned rnd(unsigned n) { x ^= x << 13; x ^= x >> 7; x ^= x << 17; return (unsigned)(x % n); }
static size_t table(int v, char *o, const uint32_t *t, int k) { char *p = o; for (int n = 0; n < k; n++)
  if (v < 3) p += sprintf(p, "%s0x%08lxUL%s", n % 5 ? "" : "    ", (unsigned long)t[n], n == k - 1 ? "\n" : (n % 5 == 4 ? ",\n" : ", "));
  else p += sprintf(p, "%s0x%08lx%s", n == 0 || n % 5 ? "" : "    ", (unsigned long)t[n], n == k - 1 ? "" : (n % 5 == 4 ? ",\n" : ", ")); return (size_t)(p - o); }
static size_t quoted(int v, char *o, const char *s) { char *p = o; for (; *s; s++) if (*s == '"' || *s == '\\') { *p++ = '\\'; *p++ = *s; }
  else if ((v == 3 && (*s < ' ' || *s > 0x7e)) || (v == 4 && ((unsigned char)*s < 0x20 || *s == 0x7f))) p += sprintf(p, "%%%02x", (unsigned char)*s); else *p++ = *s; return (size_t)(p - o); }
static char *add3(char *b, char *p, char *end, int i, int par, const char *name) { if (!(p < end - 4)) return p; if (i) *p++ = ' '; if (par) *p++ = '('; size_t r = (size_t)(end - p - 2), l = strlen(name); if (l > r) l = r; memcpy(p, name, l); p += l; if (par) *p++ = ')'; *p = 0; (void)b; return p; }
static int sel(int v, const char *a, const char *b) { if (!a || !b) return 0; if (v == 2) return !strcmp(a, b); if (v == 3) return !strcasecmp(a, b); return !strcmp(a, b) || (!strcasecmp(a, "INBOX") && !strcasecmp(b, "INBOX")); }
int main(void) { static uint32_t t[256]; static char a[8000], b[8000]; for (int r = 0; r < 300; r++) { for (int i = 0; i < 256; i++) t[i] = (uint32_t)rnd(0xffffffffu); int k = 1 + (int)rnd(256);
    assert(table(1, a, t, 256) == z12_1((uint8_t *)b, 8000, t) && !memcmp(a, b, 256 * 14));
    size_t n = table(2, a, t, k); assert(n == z12_2((uint8_t *)b, 8000, t, (size_t)k) && !memcmp(a, b, n)); n = table(3, a, t, k); assert(n == z12_3((uint8_t *)b, 8000, t, (size_t)k) && !memcmp(a, b, n)); }
  for (int r = 0; r < 30000; r++) { char s[60]; size_t n = rnd(59), m; for (size_t i = 0; i < n; i++) s[i] = (char)(rnd(5) ? 32 + rnd(95) : 1 + rnd(255)); s[n] = 0;
    assert(c27_2(s, (uint8_t *)b, 300, &m) && m == quoted(2, a, s) && !memcmp(a, b, m)); assert(c27_3(s, (uint8_t *)b, 300, &m) && m == quoted(3, a, s) && !memcmp(a, b, m)); assert(c27_4(s, (uint8_t *)b, 300, &m) && m == quoted(4, a, s) && !memcmp(a, b, m)); }
  for (int r = 0; r < 30000; r++) { size_t cap = 8 + rnd(40); memset(a, 0, 60); memset(b, 0, 60); char *p = a; size_t at = 0; for (int i = 0; i < 5; i++) { char nm[14]; size_t l = 1 + rnd(12); memset(nm, 'a' + i, l); nm[l] = 0; int par = (int)rnd(2); p = add3(a, p, a + cap, i, par, nm); at = c43_3((uint8_t *)b, cap, at, nm, par); assert(at == (size_t)(p - a) && !strcmp(a, b)); } }
  const char *box[] = { 0, "INBOX", "inbox", "work", "Work", "" }; for (int i = 0; i < 6; i++) for (int j = 0; j < 6; j++) { assert((c13_2(box[i], box[j], 0, 0, 0, 1, 0) == 2) == sel(2, box[i], box[j])); assert((c13_3(box[i], box[j], 0, 0, 0, 1, 0) == 2) == sel(3, box[i], box[j])); assert((c13_4(box[i], box[j], 0, 0, 0, 1, 0) == 2) == sel(4, box[i], box[j])); }
  puts("z12 c27 c43 c13: どの版も同じ"); }
