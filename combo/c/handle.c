#include "handle.h"
uint32_t handle_add(Handle *h, uint8_t v) { h->total += v; h->calls++; return h->total; }
size_t handle_store(struct handle_s *h, const uint8_t *s, size_t n) {
    size_t i;
    for (i = 0; i < n && i < 4; i++) h->total += s[i];
    return i;
}
uint32_t handle_total(const struct handle_s *h) { return h->total; }
size_t handle_fill(Handle *h, uint8_t *to, size_t n) {
    size_t i;
    for (i = 0; i < n && h->left > 0; i++) { to[i] = *h->src++; h->left--; }
    return i;
}
bool source_next(Source *s, uint8_t *out) {
    if (s->left == 0) return false;
    *out = *s->at++;
    s->left--;
    return true;
}
bool sink_put(struct sink_s *k, uint8_t v) {
    if (k->count == 3) return false;
    k->count++;
    k->sum += v;
    return true;
}
