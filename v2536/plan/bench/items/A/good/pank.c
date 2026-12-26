#include <stddef.h>
#include <string.h>
#include "unit.h"
#include "port.h"

static int get2(const uint8_t *p) { return p[0] << 8 | p[1]; }
static void put2(uint8_t *p, int v) { p[0] = (uint8_t)(v >> 8); p[1] = (uint8_t)v; }

int page_compact(struct page *p, uint8_t *temp, int max_frag)
{
  uint8_t *data = p->data;
  int first = p->cell_off + 2 * p->ncell, end = p->usable;
  int start = (int)fast(data, (size_t)p->usable, (size_t)p->hdr, (size_t)p->cell_off, (size_t)p->ncell, (size_t)first, (size_t)max_frag);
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
    end = (int)place(data, (size_t)p->usable, temp, (size_t)p->usable, (size_t)slot, (size_t)pc, (size_t)size, (size_t)end, (size_t)first);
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
