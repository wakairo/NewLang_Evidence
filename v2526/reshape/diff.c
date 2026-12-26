/* 元のCの該当部分と、整えた後のPankを、乱数で比べる（c27、c43、c13、s46） */
#include <assert.h>
#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include "rc27.h"
#include "rc43.h"
#include "rc13.h"
#include "rs46.h"
static unsigned long long x = 88172645463325252ull; static unsigned rnd(unsigned n) { x ^= x << 13; x ^= x >> 7; x ^= x << 17; return (unsigned)(x % n); }
/* 元: 上限2048（終わりの0を含む）を超える追加で失敗 */
struct dyn { char b[2048]; size_t n; }; static int addn(struct dyn *d, const char *s, size_t n) { if (n + d->n + 1 > 2048) return 1; memcpy(d->b + d->n, s, n); d->n += n; d->b[d->n] = 0; return 0; }
static int quoted(const char *s, struct dyn *o) { o->n = 0; o->b[0] = 0; while (*s) { int r; if (*s == '"' || *s == '\\') { r = addn(o, "\\", 1); if (!r) r = addn(o, s, 1); } else if ((unsigned char)*s < 0x20 || *s == 0x7f) { char b[4]; snprintf(b, 4, "%%%02x", (unsigned char)*s); r = addn(o, b, 3); } else r = addn(o, s, 1); if (r) return 1; s++; } return 0; }
static int eq(const char *a, const char *b) { return !strcasecmp(a, b); }
static int choose(const char *w, const char *o, int vd, int up, int cu, int ui, int q) { int sel = 0; if (w && o && (!strcmp(w, o) || (eq(w, "INBOX") && eq(o, "INBOX"))) && !vd) sel = 1;
  if (up) return 0; else if (cu && (sel || !w)) return 1; else if (!cu && sel && ui) return 2; else if (!cu && sel && q) return 3; else if (w && !sel && (cu || ui || q)) return 4; return 1; }
static int plan(long long n, int ends, long long lim, int k, unsigned short *f) { *f = ends ? 0x202 : 2; if (n > lim) return k == 2 ? 1 : k == 3 ? 2 : 0; if (k == 1) return 3; if (k == 2) { *f |= 0x1000; return 4; } if (k == 0) { *f |= 0x2000; return 5; } *f |= 0x1000; return 6; }
int main(void) {
  for (int t = 0; t < 40000; t++) { static char s[3000]; size_t n = rnd(t % 4 ? 40 : 2600); for (size_t i = 0; i < n; i++) s[i] = (char)(rnd(6) ? 32 + rnd(95) : 1 + rnd(255)); s[n] = 0;
    static struct dyn d; char o[2048]; memset(o, 0, sizeof o); size_t m; bool ok = quote_into(s, (uint8_t *)o, 2047, &m); int bad = quoted(s, &d); assert(ok == !bad); if (ok) { o[m] = 0; assert(m == d.n && !memcmp(o, d.b, m + 1)); } }
  for (int t = 0; t < 40000; t++) { size_t cap = 1 + rnd(30); char a[40] = "", b[40] = ""; char *p = a; size_t at = 0; for (int k = 0; k < 6; k++) { char v[12]; size_t l = rnd(11); memset(v, 'a' + k, l); v[l] = 0; bool par = rnd(2);
      size_t room = (size_t)(a + cap - p); int w = snprintf(p, room, "%s%s%s%s", p != a ? " " : "", par ? "(" : "", v, par ? ")" : ""); if ((size_t)w >= room) w = (int)room - 1; p += w; at = add_backend((uint8_t *)b, cap, at, v, par); assert(at == (size_t)(p - a) && !strcmp(a, b)); } }
  const char *box[] = { 0, "INBOX", "inbox", "InBoX", "work", "Work", "", "inboy" }; for (int i = 0; i < 8; i++) for (int j = 0; j < 8; j++) for (int b = 0; b < 32; b++) assert(imap_choose(box[i], box[j], b & 1, b >> 1 & 1, b >> 2 & 1, b >> 3 & 1, b >> 4 & 1) == choose(box[i], box[j], b & 1, b >> 1 & 1, b >> 2 & 1, b >> 3 & 1, b >> 4 & 1));
  for (int k = 0; k < 4; k++) for (int e = 0; e < 2; e++) for (int n = 0; n < 5; n++) { uint16_t f = 0; unsigned short g; assert(text_plan(n, e, 2, (uint8_t)k, &f) == plan(n, e, 2, k, &g) && f == g); }
  puts("c27 c43 c13 s46: 同じ"); }
