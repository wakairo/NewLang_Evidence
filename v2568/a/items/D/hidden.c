#include "../test.h"
static size_t model(char *o, const char *s) { char *p = o; for(; *s; s++) { unsigned char u = (unsigned char)*s; if(AFTER && !(u >= ' ' && u <= '~')) p += sprintf(p, "%%%02x", u); else { if(strchr("\"\\", u)) *p++ = '\\'; *p++ = *s; } } *p = 0; return (size_t)(p - o); }
int main(void)
{
  static char w[10000];
  for(int r = 0; r < 40000; r++) {
    size_t n = r % 8 ? rnd(30) : r % 16 ? 600 + rnd(1500) : 2030 + rnd(30); int kind = (int)rnd(3); char *s = malloc(n + 1);
    for(size_t i = 0; i < n; i++) s[i] = kind == 0 ? (char)(1 + rnd(255)) : kind == 1 ? (char)(32 + rnd(95)) : "a\"\\\x01\xff\x7f\x1f~ "[rnd(rnd(3) ? 1 : 9)];
    s[n] = 0; size_t m = model(w, s); char *q = quote(s);
    if(m > 2047) CHECK(!q); else { CHECK(q && strlen(q) == m && !memcmp(q, w, m + 1)); }
    free(q); free(s);
  }
  for(int c = 1; c < 256; c++) for(int l = 2040; l < 2050; l++) { static char s[3000]; memset(s, 'a', (size_t)l); s[l] = (char)c; s[l + 1] = 0; size_t m = model(w, s); char *q = quote(s); CHECK(!q == (m > 2047)); if(q) CHECK(!strcmp(q, w)); free(q); }
  fail_malloc = 1; char *q = quote("x"); fail_malloc = 0; CHECK(!q);
  puts("hidden tests passed");
}
