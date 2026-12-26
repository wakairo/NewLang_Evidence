/* s48 と c19：元のCと同じ動きか */
#include <assert.h>
#include <stdio.h>
#include "s48.h"
#include "c19.h"
static int orig(Wal *w, int b) { int rc = 0; assert(w->readLock < 0 || b == 0);
  if (b) { if (wal_enable_blocking(w)) { rc = walLockExclusive(w, 0, 1); if (rc == 0) w->writeLock = 1; wal_disable_blocking(w); } }
  else if (w->writeLock) { walUnlockExclusive(w, 0, 1); w->writeLock = 0; } return rc; }
int main(void) { int n = 0;
  for (int r = -1; r < 2; r++) for (int l = 0; l < 2; l++) for (int f = 0; f < 2; f++) for (int k = 0; k < 2; k++) for (int b = 0; b < 2; b++) {
    if (r >= 0 && b) continue;
    Wal x = { 0, (int16_t)r, (uint8_t)l, 0, f, k }, y = x; int p = orig(&x, b), q = sqlite3WalWriteLock(&y, b);
    assert(p == q && x.writeLock == y.writeLock && x.calls == y.calls && x.readLock == y.readLock); n++; }
  for (int e = 0; e < 2; e++) { Curl_easy d = { { 7 }, 0 }; Curl_pgrsSendPause(&d, e); assert(d.progress.speeder_c == (e ? 7u : 0u) && d.init == !e); n++; }
  printf("mini %d 通り同じ\n", n); }
