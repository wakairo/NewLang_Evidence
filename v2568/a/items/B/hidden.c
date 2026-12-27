#include "../test.h"
int main(void)
{
  for(int r = 0; r < 60000; r++) {
    size_t a = rnd(60), c = a ? rnd(60) : 0; char *p = malloc(a), *q = malloc(c), all[120], got[120]; size_t n = 0, done = 0;
    for(size_t i = 0; i < a; i++) all[i] = p[i] = (char)rnd(256);
    for(size_t i = 0; i < c; i++) all[a + i] = q[i] = (char)rnd(256);
    static const int64_t big[] = { 0, 1, INT64_MAX, (int64_t)1 << 32, ((int64_t)1 << 32) + 3 };
    int64_t sp = rnd(3) ? (int64_t)rnd(80) : big[rnd(5)];
    struct sender s = { { p, (int64_t)a }, { q, (int64_t)c }, sp };
    while(done < a + c) {
      size_t room = rnd(70), part = done < a ? a - done : a + c - done, want = part < room ? part : room;
      if(AFTER && sp && (uint64_t)sp < want) want = (size_t)sp;
      char *b = malloc(room); size_t x = send_more(&s, b, room);
      CHECK(x == want); memcpy(got + n, b, x); n += x; done += x; free(b);
    }
    char b[4]; CHECK(send_more(&s, b, 4) == 0); CHECK(n == a + c && !memcmp(got, all, n)); free(p); free(q);
  }
  puts("hidden tests passed");
}
