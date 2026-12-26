/* gzclose_r と gzclose_w は、向きが違うと Z_STREAM_ERROR を返し、何も解放しない */
#include <stdio.h>
#include "zlib.h"
int main(int c, char **v) { (void)v; gzFile w = gzopen("mode.tmp", c > 1 ? "rb" : "wb"); int r = c > 1 ? gzclose_w(w) : gzclose_r(w); printf("%s: %d\n", c > 1 ? "読む物に gzclose_w" : "書く物に gzclose_r", r); fflush(stdout); w = NULL; remove("mode.tmp"); return 0; }
