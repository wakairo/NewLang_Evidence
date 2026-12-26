# page_compact

`page_compact(d, temp, p, max_frag) -> bool`. `d` is the page; its length is the usable size. `p` is `Page { hdr, cells, count }`: offset of the page header, offset of the cell pointer array, number of cells.

A page is laid out as: header, cell pointer array, gap, content area up to the end of the page.
The content area holds the cells and the free blocks. In a well-formed page they do not overlap, and all of them start at or after the content start. All numbers in a page are 2 bytes, high byte first.

Header, at offset `hdr`: bytes 1-2 offset of the first free block (0: none); bytes 5-6 content start; byte 7 number of fragment bytes. The cell pointer array (`count` offsets) starts at `cells`.
A free block starts with the offset of the next free block (0: none) and its own size. Every cell and every free block takes at least 4 bytes. The first two bytes of a cell are its size.

`page_compact` moves all free space of the page into the gap. `temp` is a scratch buffer that does not overlap the page.

- Returns true on success. After success the first-free-block field is 0, the content start is right, and every byte of the gap is 0.
- Returns false if the page is damaged. The contents of the page are then unspecified.
- It never stops the program on a page that the caller may pass, even if the page is damaged.

The caller guarantees: `d` has 512 to 32768 bytes and `temp` has the same length and does not overlap `d`; `hdr` is 0 or 100; `cells` is `hdr + 8` or `hdr + 12`; the cell pointer array ends inside the page; the free blocks are in ascending order; each free block starts at 1 or later and ends inside the page. Nothing else about the bytes in the page is guaranteed.

Today the page is always rebuilt: the cells are packed against the end of the page in the order of the pointer array, and the fragment count becomes 0. `max_frag` is ignored. The rebuild looks only at the cells: it returns false if a cell pointer points into the last 3 bytes of the page, if a cell does not lie between the pointer array and the end of the page, or if the cells do not fit, and it does not look at the free blocks or the old content start.

## The change

Rebuilding is slow. When the page has one or two free blocks and its fragment count is not more than `max_frag`, do not rebuild it. Instead:

- keep the cells in the order in which they lie in the page, and move each cell toward the end of the page by the total size of the free blocks that lie after it;
- adjust the cell pointers to match;
- leave the fragment count as it is. What the fragment bytes themselves contain afterwards does not matter.

On this path the free blocks and the content start matter: a page in which they contradict the layout above is damaged. A cell pointer that does not point to a cell needs no check of its own: any new value for it is fine. In all other cases, rebuild the page as today.
