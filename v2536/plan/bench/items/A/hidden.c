#include "page.h"
int main(void)
{
  long fast = 0, damaged = 0;
  for(int r = 0; r < 60000; r++) {
    static const int u[] = { 512, 1024, 4096, 32768 };
    int us = u[rnd(rnd(20) ? 3 : 4)], hdr = rnd(2) ? 0 : 100, nc = (int)rnd(us == 512 ? 20 : 50), k = (int)rnd(4), fr = (int)rnd(4), mf = (int)rnd(4);
    struct made m = make(us, hdr, rnd(2) ? 8 : 12, nc, k, fr, mf);
    if(!m.data) continue;
    us = m.usable;
    int quick = k >= 1 && k <= 2 && m.frag <= mf;
    if(rnd(5)) { CHECK(run(&m, mf) == 0); CHECK(!memcmp(m.data, m.want, (size_t)us)); fast += quick; }
    else if(quick) {   /* 並びと合わないページ */
      int how = (int)rnd(4), bad = 0;
      if(how == 0 && k == 2) { int most = us - m.f[0]; int z = m.f[1] - m.f[0] + 1 + (int)rnd(8); if(z > most) z = most; if(rnd(2)) z = m.f[1] - m.f[0] + 1; s2(m.data + m.f[0] + 2, z); bad = 1; }
      else if(how == 1 && m.f[0] < us - 1) { s2(m.data + hdr + 5, m.f[0] + 1 + (int)rnd((unsigned)(us - m.f[0] - 1))); bad = 1; }
      else if(how == 2) { s2(m.data + hdr + 5, (int)rnd((unsigned)m.first)); bad = 1; }
      else if(nc) { s2(m.data + m.off + 2 * (int)rnd((unsigned)nc), (int)rnd(65536)); }
      int x = run(&m, mf); if(bad && AFTER) { CHECK(x == -1); damaged++; }
    } else if(nc) { s2(m.data + m.off + 2 * (int)rnd((unsigned)nc), rnd(2) ? (int)rnd((unsigned)m.first) : us - (int)rnd(4)); CHECK(run(&m, mf) == -1 || quick); }
    drop(&m);
  }
#if AFTER
  CHECK(fast > 1000 && damaged > 100);
#endif
  puts("hidden tests passed");
}
