#include "unit.h"
#include "port.h"
int page_compact(struct page *p, uint8_t *temp, int max_frag) { return t_compact(p->data, (size_t)p->usable, temp, (size_t)p->usable, (size_t)p->hdr, (size_t)p->cell_off, (size_t)p->ncell, (size_t)max_frag) ? 0 : -1; }
