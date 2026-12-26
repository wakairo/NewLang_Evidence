/* pause_core.nl が呼ぶC */
#include "curl_setup.h"
#include "urldata.h"
static inline void easy_set_speeder_c(struct Curl_easy *s, uint32_t v) { s->progress.speeder_c = v; }
static inline void pgrs_speedinit(struct Curl_easy *data) { memset(&data->state.keeps_speed, 0, sizeof(struct curltime)); }
