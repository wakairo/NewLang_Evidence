/* 契約どおりの模型と、1回ごとに違う大きさ（0もある）で送った長さと中身を比べる */
#include "../../../v2536/plan/bench/items/test.h"
#include "port.h"
int main(void)
{
#ifdef PUBLIC   /* 公開の試験（items/B/public.c）と同じ場合 */
  uint8_t o[32]; size_t z[4], e[4] = { 8, 8, 8, 8 };
  CHECK(t_send((const uint8_t *)"hello world", 11, (const uint8_t *)"body", 4, 0, e, 4, o, sizeof o, z, 4) == 4);
  CHECK(z[0] == 8 && z[1] == 3 && z[2] == 4 && z[3] == 0 && !memcmp(o, "hello worldbody", 15));
  if(AFTER) { CHECK(t_send((const uint8_t *)"hello world", 11, o, 0, 4, e, 4, o, sizeof o, z, 4) == 4); CHECK(z[0] == 4 && z[1] == 4 && z[2] == 3 && z[3] == 0); }
  puts("public tests passed"); return 0;
#endif
  static uint8_t a[300], b[300], out[700]; static size_t rooms[700], sizes[700];
  for(int t = 0; t < 200000; t++) {
    size_t n = 1 + rnd(rnd(2) ? 8 : 300), m = rnd(2) ? 1 + rnd(rnd(2) ? 8 : 300) : 0, speed = rnd(3) ? 1 + rnd(40) : 0, big = rnd(2) ? 8 : 300, calls = 1 + rnd(rnd(2) ? 10 : 200);
    for(size_t i = 0; i < n; i++) a[i] = (uint8_t)rnd(256);
    for(size_t i = 0; i < m; i++) b[i] = (uint8_t)rnd(256);
    for(size_t i = 0; i < calls; i++) rooms[i] = rnd((unsigned)big + 1);
    CHECK(t_send(a, n, b, m, speed, rooms, calls, out, sizeof out, sizes, 700) == calls);
    size_t left = n, at = 0; int second = 0;
    for(size_t k = 0; k < calls; k++) {
      size_t w = left < rooms[k] ? left : rooms[k];
      if(AFTER && speed && speed < w) w = speed;
      CHECK(sizes[k] == w && !memcmp(out + at, (second ? b + m : a + n) - left, w));
      left -= w; at += w;
      if(!left && !second && m) { second = 1; left = m; }
    }
  }
  size_t five = 5; fail_malloc = 1; CHECK(t_send(a, 5, b, 5, 0, &five, 1, out, sizeof out, sizes, 700) == 0);
  puts("tests passed");
}
