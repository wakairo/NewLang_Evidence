/* 辞書（z32）と、壊れた・切れた・続いたgzip（z23）の結果を1つの数にする */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "zlib.h"
static unsigned long h = 5381; static void mix(const void *p, size_t n) { const unsigned char *b = p; while (n--) h = h * 33 + *b++; }
int main(void) {
  static unsigned char in[200000], out[260000], back[200000], dict[32768]; for (size_t i = 0; i < sizeof in; i++) in[i] = (unsigned char)((i * i >> 7) ^ (i % 251));
  uLongf n = sizeof out; compress(out, &n, in, sizeof in);
  for (int step = 1; step < 60000; step = step * 3 + 1) { z_stream s; memset(&s, 0, sizeof s); inflateInit(&s); s.next_in = out; s.avail_in = (uInt)n; s.next_out = back; uInt k = 0; int r;
    do { size_t room = sizeof back - s.total_out; s.avail_out = (uInt)(room < (size_t)step ? room : (size_t)step); r = inflate(&s, Z_NO_FLUSH); if (step > 100 || s.total_out % 997 == 0) { inflateGetDictionary(&s, dict, &k); mix(&k, sizeof k); mix(dict, k); } } while (r == Z_OK && s.total_out < sizeof back); inflateEnd(&s); }
  const char *f = "t.gz"; gzFile g = gzopen(f, "wb"); gzwrite(g, in, 100000); gzclose(g); FILE *q = fopen(f, "rb"); size_t z = fread(out, 1, sizeof out, q); fclose(q);
  for (int c = 0; c < 60; c++) { size_t m = z; static unsigned char t[600000]; memcpy(t, out, z); if (c < 20) m = z * (size_t)c / 20; else if (c < 40) t[z * (size_t)(c - 20) / 20] ^= 0x55; else if (c < 50) { memcpy(t + z, out, z); m = 2 * z; } else { memset(t + z, c, 100); m = z + 100; }
    q = fopen(f, "wb"); fwrite(t, 1, m, q); fclose(q); g = gzopen(f, "rb"); gzbuffer(g, 512u << (c % 5)); int r, e; while ((r = gzread(g, back, 7777)) > 0) mix(back, (size_t)r); mix(&r, sizeof r); const char *w = gzerror(g, &e); mix(w, strlen(w)); mix(&e, sizeof e); e = gzeof(g); mix(&e, sizeof e); gzclose(g); }
  remove(f); printf("%016lx\n", h); }
