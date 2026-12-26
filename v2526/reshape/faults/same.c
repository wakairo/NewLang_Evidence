/* 同じ誤りを、整えたCに入れた物。gcc が指すか */
#include <stdbool.h>
#include <stdint.h>
#include <string.h>
bool put27(uint8_t *out, size_t n, size_t *used, uint8_t c) { if (*used <= n) { out[*used] = c; ++*used; return true; } return false; }
size_t put43(uint8_t *out, size_t n, size_t at, const char *s) { (void)n; size_t i = 0; while (s[i] && i < 64) { out[at + i] = (uint8_t)s[i]; i++; } return at + i; }
void dict_window(const uint8_t *w, size_t n, uint8_t *to, size_t have, size_t next) { (void)n; memcpy(to, w + next, have - next); memcpy(to + (have - next), w, next); }
void dict_place(const uint8_t *w, size_t n, uint8_t *to, size_t have, size_t next) { if (have > n || next > have) return; memcpy(to, w + next, have - next); memcpy(to + have, w, next); }
void put39(uint8_t *out, size_t n, size_t *pending, uint8_t c) { if (*pending <= n) out[(*pending)++] = c; }
int send_part(const uint8_t *b, size_t n, size_t *sent);
int send48(const uint8_t *b, size_t n) { size_t at = 0; while (at < n) { size_t s; int r = send_part(b + at, n, &s); if (r) return r; at += s; } return 0; }
