/* Random commands: the program against a slow model. -DSIZE and -DCOUNT: bytes of these numbers. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "port.h"
typedef struct { unsigned at, n, c; } T;
int main(void) { static uint8_t in[4000], out[9000], want[9000]; srand(7);
  for (long r = 0; r < 400000; r++) { size_t n = 0, w = 0, used = 9; static T t[200]; int m = 0, k = rand() % 60, v = 1 + rand() % 12, z = 2 + rand() % 9;
    for (int j = 0; j < k; j++) { int x = rand() % v, l = x % 4; uint8_t kind = rand() % 10 < z ? 'A' : 'D';
      in[n] = kind; for (int s = SIZE, q = 1; s--;) in[n+q++] = l >> 8 * s; for (int q = 0; q < l; q++) in[n+1+SIZE+q] = q ? 'a' : x; 
      int f = -1; for (int q = 0; q < m; q++) if (t[q].n == (unsigned)l && !memcmp(in + t[q].at, in + n + 1 + SIZE, l)) f = q;
      if (kind == 'A') { if (f >= 0) t[f].c++; else t[m++] = (T){n + 1 + SIZE, l, 1}; }
      else if (f >= 0) { memmove(t + f, t + f + 1, (m - f - 1) * sizeof *t); m--; }
      n += 1 + SIZE + l; }
    for (int q = 0; q < m; q++) { for (int s = SIZE; s--;) want[w++] = t[q].n >> 8 * s; for (int s = COUNT; s--;) want[w++] = t[q].c >> 8 * s; memcpy(want + w, in + t[q].at, t[q].n); w += t[q].n; }
    size_t cap = w + rand() % 2; if (run(in, n, out, cap, &used) || used != w || memcmp(out, want, w)) { printf("WRONG in round %ld\n", r); return 1; } }
  puts("400000 rounds agree"); }
