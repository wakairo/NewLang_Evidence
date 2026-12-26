#include <stddef.h>
#include <string.h>
#include "unit.h"

static int get2(const uint8_t *p) { return p[0] << 8 | p[1]; }
static void put2(uint8_t *p, int v) { p[0] = (uint8_t)(v >> 8); p[1] = (uint8_t)v; }

/* Puts one cell in front of `end`. Returns its new offset, or 0 if the page is damaged. */
static int place(uint8_t *data, const uint8_t *src, int usable, int slot, int pc, int size, int end, int first)
{
  int to = end - size;
  if(pc < first || size > usable - pc || to < first)
    return 0;
  put2(data + slot, to);
  memcpy(data + to, src + pc, (size_t)size);
  return to;
}

/* Moves cell by cell. Same results as slide(), but bytes that belong to no cell are left alone. */
static int slide(struct page *p, uint8_t *data, uint8_t *temp, int first, int max_frag)
{
  int hdr = p->hdr, f = get2(data + hdr + 1), g, top = get2(data + hdr + 5), size, size2 = 0;
  if(data[hdr + 7] > max_frag || !f) return 1;
  g = get2(data + f);
  if(g && get2(data + g)) return 1;
  size = get2(data + f + 2);
  if(top < first || top > f) return 0;
  if(g) { if(f + size > g) return 0; size2 = get2(data + g + 2); }
  memcpy(temp, data, (size_t)p->usable);
  for(int i = 0; i < p->ncell; i++) {
    uint8_t *slot = data + p->cell_off + 2 * i;
    int pc = get2(slot), by = pc < f ? size + size2 : pc < g ? size2 : 0, n;
    if(pc < top || pc > p->usable - 4) return 0;
    n = p->cell_size(temp + pc, p->usable - pc);
    if(n < 0 || n > p->usable - pc - by) return 0;
    memcpy(data + pc + by, temp + pc, (size_t)n);
    put2(slot, pc + by);
  }
  return top + size + size2;
}

int page_compact(struct page *p, uint8_t *temp, int max_frag)
{
  uint8_t *data = p->data;
  int first = p->cell_off + 2 * p->ncell, end = p->usable;
  int start = slide(p, data, temp, first, max_frag);
  if(!start)
    return -1;
  if(start > 1) {
    end = start;
    goto done;
  }
  memcpy(temp, data, (size_t)p->usable);
  for(int i = 0; i < p->ncell; i++) {
    int slot = p->cell_off + 2 * i, pc = get2(data + slot);
    if(pc < first || pc > p->usable - 4)
      return -1;
    int size = p->cell_size(temp + pc, p->usable - pc);
    if(size < 0 || size > p->usable)
      return -1;
    end = place(data, temp, p->usable, slot, pc, size, end, first);
    if(!end)
      return -1;
  }
  data[p->hdr + 7] = 0;
done:
  put2(data + p->hdr + 1, 0);
  put2(data + p->hdr + 5, end);
  memset(data + first, 0, (size_t)(end - first));
  return 0;
}
