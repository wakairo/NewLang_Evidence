/* ws_core.nl が呼ぶC。Curl_xfer_send と Curl_timeleft_ms は、curl の物をそのまま呼ぶ */
#include "curl_setup.h"
#include "urldata.h"
#include "connect.h"
#include "curl_trc.h"
#include "select.h"
#include "transfer.h"
static inline int32_t conn_sock(const struct Curl_easy *d) { return d->conn->chain.sock; }
static inline int32_t wait_writable(int32_t sock, int64_t ms) { return SOCKET_WRITABLE(sock, ms); }
static inline void fail_timeout(struct Curl_easy *data) { failf(data, "[WS] Timeout waiting for socket becoming writable"); }
static inline void fail_wait(struct Curl_easy *data) { failf(data, "[WS] Error while waiting for socket becoming writable"); }
