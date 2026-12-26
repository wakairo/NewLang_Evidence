/* ws_diff.c 用の、偽の curl */
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
struct Curl_easy { int32_t sock; int calls, fails; int64_t waited; size_t n; char out[64]; };
uint32_t Curl_xfer_send(struct Curl_easy *, const void *, size_t, bool, size_t *);
int64_t Curl_timeleft_ms(struct Curl_easy *);
int32_t wait_writable(int32_t, int64_t);
static inline int32_t conn_sock(const struct Curl_easy *d) { return d->sock; }
static inline void fail_timeout(struct Curl_easy *d) { d->fails++; }
static inline void fail_wait(struct Curl_easy *d) { d->fails += 100; }
