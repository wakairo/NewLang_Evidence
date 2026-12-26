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

/* Closes one or two free blocks. Returns the new content start, 0 if the page is damaged, 1 if the page has to be rebuilt. */
static int slide(uint8_t *data, int hdr, int cell_off, int ncell, int first, int max_frag)
{
  int f = get2(data + hdr + 1), g, top, size, size2 = 0;
  if(data[hdr + 7] > max_frag || !f)
    return 1;
  g = get2(data + f);
  if(g && get2(data + g))
    return 1;
  size = get2(data + f + 2);
  top = get2(data + hdr + 5);
  if(top < first || top > f)
    return 0;
  if(g) {
    if(f + size >= g)
      return 0;
    size2 = get2(data + g + 2);
    memmove(data + f + size + size2, data + f + size, (size_t)(g - f - size));
  }
  memmove(data + top + size + size2, data + top, (size_t)(f - top));
  for(int i = 0; i < ncell; i++) {
    uint8_t *slot = data + cell_off + 2 * i;
    int pc = get2(slot);
    if(pc < f)
      put2(slot, pc + size + size2);
    else if(pc < g)
      put2(slot, pc + size2);
  }
  return top + size + size2;
}

int page_compact(struct page *p, uint8_t *temp, int max_frag)
{
  uint8_t *data = p->data;
  int first = p->cell_off + 2 * p->ncell, end = p->usable;
  int start = slide(data, p->hdr, p->cell_off, p->ncell, first, max_frag);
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
