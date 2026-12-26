/* 契約どおりの模型と、送った1回ごとの長さと中身を比べる */
#include "../../../v2536/plan/bench/items/test.h"
#include "port.h"
int main(void)
{
#ifdef PUBLIC   /* 公開の試験（items/B/public.c）と同じ場合 */
  uint8_t o[20]; size_t z[8]; size_t r = t_send((const uint8_t *)"hello world", 11, (const uint8_t *)"body", 4, 0, 8, o, sizeof o, z, 8);
  CHECK(r == 3 && z[0] == 8 && z[1] == 3 && z[2] == 4 && !memcmp(o, "hello worldbody", 15));
  if(AFTER) { r = t_send((const uint8_t *)"hello world", 11, o, 0, 4, 8, o, sizeof o, z, 8); CHECK(r == 3 && z[0] == 4 && z[1] == 4 && z[2] == 3); }
  puts("public tests passed"); return 0;
#endif
  static uint8_t a[300], b[300], out[700]; static size_t sizes[700];
  for(int t = 0; t < 200000; t++) {
    size_t n = 1 + rnd(rnd(2) ? 8 : 300), m = rnd(2) ? 1 + rnd(rnd(2) ? 8 : 300) : 0, speed = rnd(3) ? 1 + rnd(40) : 0, size = 1 + rnd(rnd(2) ? 8 : 300);
    for(size_t i = 0; i < n; i++) a[i] = (uint8_t)rnd(256);
    for(size_t i = 0; i < m; i++) b[i] = (uint8_t)rnd(256);
    size_t r = t_send(a, n, b, m, speed, size, out, sizeof out, sizes, 700), k = 0, at = 0;
    for(int p = 0; p < 2; p++) for(size_t left = p ? m : n; left; k++) { size_t w = left < size ? left : size; if(AFTER && speed && speed < w) w = speed; CHECK(k < r && sizes[k] == w); left -= w; at += w; }
    CHECK(k == r && at == n + m && !memcmp(out, a, n) && !memcmp(out + n, b, m));
  }
  fail_malloc = 1; CHECK(t_send(a, 5, b, 5, 0, 5, out, sizeof out, sizes, 700) == 0);
  puts("tests passed");
}
