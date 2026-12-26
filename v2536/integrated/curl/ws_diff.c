/* c48 を、途中までしか送れない、時間切れ、待ちの失敗、送る失敗を混ぜて、上流のCの写しと比べる。実物の試験は、途中まで送る道を通らないので */
#include <stdio.h>
#include <string.h>
#include "ws_fake.h"
#include "ws_core.h"
static struct Curl_easy *now;
static unsigned s = 1; static unsigned rnd(unsigned n) { s = s * 1664525u + 1013904223u; return (s >> 8) % n; }
uint32_t Curl_xfer_send(struct Curl_easy *d, const void *b, size_t n, bool eos, size_t *w) {
  (void)eos; d->calls++; if(!rnd(12)) { *w = 0; return 7 + rnd(80); }
  size_t k = rnd(3) ? rnd((unsigned)n + 1) : n; memcpy(d->out + d->n, b, k); d->n += k; *w = k; return 0; }
int64_t Curl_timeleft_ms(struct Curl_easy *d) { d->calls += 100; return rnd(15) ? rnd(4) : -1; }
int32_t wait_writable(int32_t f, int64_t ms) { now->waited = (now->waited * 31 + ms + f) % 1000000007; return rnd(15) ? 1 : -1; }
static uint32_t orig(struct Curl_easy *data, const char *buffer, size_t buflen) {
  uint32_t result = 0; size_t nwritten;
  while(buflen) {
    result = Curl_xfer_send(data, buffer, buflen, false, &nwritten);
    if(result) return result;
    buffer += nwritten; buflen -= nwritten;
    if(buflen) { int32_t sock = data->sock; int64_t left_ms = Curl_timeleft_ms(data);
      if(left_ms < 0) { fail_timeout(data); return 55; }
      if(sock == -1) return 55;
      if(wait_writable(sock, left_ms ? left_ms : 500) < 0) { fail_wait(data); return 55; } } }
  return result; }
int main(void) { static char b[64]; for(int i = 0; i < 64; i++) b[i] = (char)i; long part = 0, bad = 0;
  for(int r = 0; r < 300000; r++) { struct Curl_easy x, y; memset(&x, 0, sizeof x); x.sock = rnd(20) ? 5 : -1; memcpy(&y, &x, sizeof x); size_t n = rnd(64); unsigned keep = s;
    now = &x; uint32_t p = orig(&x, b, n); unsigned end = s; s = keep; now = &y; uint32_t q = send_blocking(&y, (uint8_t *)b, n);
    if(p != q || end != s || memcmp(&x, &y, sizeof x)) { puts("違う"); return 1; }
    part += x.calls > 100; bad += p != 0; }
  printf("30万通り同じ（途中まで送る %ld、失敗 %ld）\n", part, bad); }
