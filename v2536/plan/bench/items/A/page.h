/* 試験の側が並びを知っているページを作り、期待する結果も並びから作る */
#include "../test.h"
static int g2(const uint8_t *p) { return p[0] << 8 | p[1]; }
static void s2(uint8_t *p, int v) { p[0] = (uint8_t)(v >> 8); p[1] = (uint8_t)v; }
static int csize(const uint8_t *c, int room) { return room < 2 ? room + 1 : g2(c); }
struct made { uint8_t *data, *want, *any; int usable, hdr, off, ncell, first, nfree, frag, top, f[8], fs[8], order[400]; };
struct block { int at, size, kind, cell; };  /* kind 0 セル、1 空き、2 かけら */
/* nfree個の空き。maxfragより多いかけらがあれば作り直しの道になる */
static struct made make(int usable, int hdr, int extra, int ncell, int nfree, int nfrag, int maxfrag)
{
  struct made m = { 0 }; static struct block b[1000]; int n = 0, sum = 0, at, k = 0, c = 0, left = nfree, fr = nfrag;
  m.usable = usable; m.hdr = hdr; m.off = hdr + extra; m.ncell = ncell; m.nfree = nfree; m.first = m.off + 2 * ncell;
  while(c < ncell || left) {   /* 隣り合う空きは、半分の時だけ、間にかけらを入れる */
    int rest = ncell - c, kind = left && (!rest || (rnd((unsigned)(rest + left)) < (unsigned)left && (!n || b[n - 1].kind != 1))) ? 1 : 0;
    if(kind && n && b[n - 1].kind == 1 && rnd(2)) { b[n].kind = 2; b[n++].size = 1; fr = fr > 0 ? fr - 1 : 0; m.frag++; }
    b[n].kind = kind; b[n].size = 4 + (int)rnd(rnd(4) ? 12 : 40);
    if(kind) left--; else b[n].cell = c++;
    n++;
    if(fr > 0 && rnd(3) == 0) { b[n].kind = 2; b[n++].size = 1; fr--; m.frag++; }
  }
  for(int i = 0; i < n; i++) sum += b[i].size;
  if(sum > usable - m.first) return m;
  if(rnd(4) == 0 && sum + m.first >= 512) m.usable = usable = sum + m.first + (int)rnd(4);   /* すきまがほとんど無いページ */
  m.data = malloc((size_t)usable); m.want = malloc((size_t)usable); m.any = calloc((size_t)usable, 1);
  for(int i = 0; i < usable; i++) m.data[i] = (uint8_t)rnd(256);
  at = m.top = usable - sum;
  int *perm = m.order;
  for(int i = 0; i < ncell; i++) perm[i] = i;
  for(int i = ncell - 1; i > 0; i--) { int j = (int)rnd((unsigned)i + 1), t = perm[i]; perm[i] = perm[j]; perm[j] = t; }
  m.data[hdr + 7] = (uint8_t)m.frag; s2(m.data + hdr + 5, m.top); s2(m.data + hdr + 1, 0);
  for(int i = 0; i < n; i++) { b[i].at = at; if(b[i].kind == 0) { s2(m.data + at, b[i].size); s2(m.data + m.off + 2 * perm[b[i].cell], at); }
    else if(b[i].kind == 1) { m.f[k] = at; m.fs[k++] = b[i].size; } at += b[i].size; }
  for(int i = 0; i < k; i++) { s2(m.data + m.f[i], i + 1 < k ? m.f[i + 1] : 0); s2(m.data + m.f[i] + 2, m.fs[i]); }
  if(k) s2(m.data + hdr + 1, m.f[0]);
  memcpy(m.want, m.data, (size_t)usable);
  int start;
  if(AFTER && k >= 1 && k <= 2 && m.frag <= maxfrag) {
    int to = usable;
    for(int i = n - 1; i >= 0; i--) { if(b[i].kind == 1) continue; to -= b[i].size; memcpy(m.want + to, m.data + b[i].at, (size_t)b[i].size);
      if(b[i].kind == 0) s2(m.want + m.off + 2 * perm[b[i].cell], to); else memset(m.any + to, 1, (size_t)b[i].size); }
    start = to;
  } else {
    int to = usable;
    for(int i = 0; i < ncell; i++) { int pc = g2(m.data + m.off + 2 * i), z = g2(m.data + pc); to -= z; memcpy(m.want + to, m.data + pc, (size_t)z); s2(m.want + m.off + 2 * i, to); }
    m.want[hdr + 7] = 0; start = to;
  }
  s2(m.want + hdr + 1, 0); s2(m.want + hdr + 5, start); memset(m.want + m.first, 0, (size_t)(start - m.first));
  return m;
}
static int run(struct made *m, int maxfrag)
{
  uint8_t *t = malloc((size_t)m->usable); struct page p = { m->data, m->usable, m->hdr, m->off, m->ncell, csize };
  int r = page_compact(&p, t, maxfrag); free(t); return r;
}
/* かけらの中身は、契約に無いので比べない */
static int same(const struct made *m) { for(int i = 0; i < m->usable; i++) if(!m->any[i] && m->data[i] != m->want[i]) return 0; return 1; }
static void drop(struct made *m) { free(m->any); free(m->data); free(m->want); }
