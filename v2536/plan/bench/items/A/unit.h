#include <stdint.h>
struct page {
  uint8_t *data;   /* `usable` bytes */
  int usable;      /* 512 .. 32768 */
  int hdr;         /* offset of the page header, 0 or 100 */
  int cell_off;    /* offset of the cell pointer array: hdr + 8 or hdr + 12 */
  int ncell;       /* number of cells */
  int (*cell_size)(const uint8_t *cell, int room); /* size of the cell that starts at `cell`; reads at most `room` bytes */
};
int page_compact(struct page *p, uint8_t *temp, int max_frag);
