/* Hand-written C model. Used only to check the drivers before any Pank run. */
#ifndef R12_REF_H
#define R12_REF_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#define STOP() abort()
#define NN(p) do { if (!(p)) STOP(); } while (0)
static inline void rng(const void *p, size_t n, size_t sz, size_t al) {
    if (n > (size_t)PTRDIFF_MAX / sz) STOP();
    if ((uintptr_t)p > UINTPTR_MAX - n * sz) STOP();
    if (n && (uintptr_t)p % al) STOP();
}
static inline void lap(const void *p, size_t pb, const void *q, size_t qb) {
    uintptr_t a = (uintptr_t)p, b = (uintptr_t)q;
    if (pb && qb && a < b + qb && b < a + pb) STOP();
}
#define R(p, n) rng((p), (n), sizeof *(p), _Alignof(__typeof__(*(p))))
#define L(p, n, q, m) lap((p), (n) * sizeof *(p), (q), (m) * sizeof *(q))
#define F static inline __attribute__((unused))
F int32_t clamp_level(int32_t x, int32_t lo, int32_t hi) { return x < lo ? lo : x > hi ? hi : x; }
F uint32_t next_ticket(uint32_t t) { return t + 1u; }
F uint64_t half_up(uint64_t n) { return n / 2 + n % 2; }
F bool flip_flag(bool on) { return !on; }
F uint8_t swap_nibbles(uint8_t b) { return (uint8_t)(b << 4 | b >> 4); }
F size_t pages_for(size_t b) { return b / 4096 + (b % 4096 != 0); }
F size_t cap_samples(int16_t *s, size_t n, int16_t lim) { NN(s); R(s, n); size_t c = 0; for (size_t i = 0; i < n; i++) if (s[i] > lim) { s[i] = lim; c++; } return c; }
F size_t count_above(const int16_t *s, size_t n, int16_t lim) { NN(s); R(s, n); size_t c = 0; for (size_t i = 0; i < n; i++) c += s[i] > lim; return c; }
F uint32_t first_or(const uint32_t *s, size_t n, uint32_t m, uint32_t e) { if (!s) return m; R(s, n); return n ? s[0] : e; }
F uint8_t clear_all(uint32_t *s, size_t n) { if (!s) return 0; R(s, n); for (size_t i = 0; i < n; i++) s[i] = 0; return n ? 2 : 1; }
F size_t comma_count(const char *s) { size_t c = 0; if (s) for (; *s; s++) c += *s == ','; return c; }
F size_t name_length(const char *s) { NN(s); return strlen(s); }
F uint8_t last_char(const char *s) { NN(s); size_t n = strlen(s); return n ? (uint8_t)s[n - 1] : 0; }
F uint32_t effective_timeout(const uint32_t *s, uint32_t f) { return !s ? f : *s > 3600 ? 3600 : *s; }
F uint8_t flag_state(const bool *f) { return !f ? 2 : *f; }
F int64_t offset_or_zero(const int64_t *o) { return o ? *o : 0; }
F void split_seconds(uint32_t t, uint32_t *m, uint32_t *s) { NN(m); NN(s); R(m, 1); R(s, 1); L(m, 1, s, 1); *m = t / 60; *s = t % 60; }
F bool safe_divide(int32_t n, int32_t d, int32_t *q) { NN(q); if (!d || (d == -1 && n == INT32_MIN)) return false; *q = n / d; return true; }
F bool bump(uint8_t *c, const uint8_t *s) { NN(c); NN(s); L(c, 1, s, 1); if (*c + *s > 255) return false; *c = (uint8_t)(*c + *s); return true; }
F uint16_t header_sum(const uint8_t *h) { NN(h); return (uint16_t)(h[0] + h[1] + h[2] + h[3]); }
F void reverse_words(uint32_t *w) { NN(w); uint32_t t = w[0]; w[0] = w[2]; w[2] = t; }
F bool load_key(uint8_t *k, const uint8_t *s, size_t n) { NN(k); NN(s); R(s, n); L(k, 4, s, n); if (n < 4) return false; memcpy(k, s, 4); return true; }
F size_t copy_forward(uint8_t *d, size_t dn, const uint8_t *s, size_t sn) { NN(d); NN(s); size_t i = 0; for (; i < sn && i < dn; i++) d[i] = s[i]; return i; }
F bool add_into(uint32_t *t, size_t tn, const uint32_t *p, size_t pn) { NN(t); NN(p); if (tn != pn) return false; for (size_t i = 0; i < tn; i++) t[i] += p[i]; return true; }
F void fill_from(uint32_t *d, size_t n, const uint32_t *v, size_t *w) { NN(d); NN(w); R(d, n); uint32_t x = v ? *v : 0; L(d, n, w, 1); if (!v) { *w = 0; return; } for (size_t i = 0; i < n; i++) d[i] = x; *w = n; }
F size_t echo_through(const size_t *b, size_t *o) { NN(o); size_t x = b ? *b : 0; *o = 7; return x; }
F size_t mark_pair(const uint32_t *s, size_t n, uint32_t *m) { NN(s); NN(m); R(s, n); L(s, n, m, 1); *m = 9; return n; }
F bool same_value(const uint32_t *a, const uint32_t *b) { NN(a); NN(b); return *a == *b; }
F size_t note_span(uint8_t *w, const uint16_t *s, size_t n) { NN(w); NN(s); R(s, n); *w = 1; return n; }
F size_t note_out(uint8_t *w, uint16_t *s, size_t n) { NN(w); NN(s); R(s, n); *w = 1; return n; }
F uint32_t note_ref(uint8_t *w, const uint32_t *i) { NN(w); NN(i); *w = 1; return *i; }
F void note_array(uint8_t *w, uint32_t *b) { NN(w); NN(b); *w = 1; b[0] = 5; }
F size_t note_text(uint8_t *w, const char *t) { NN(w); NN(t); *w = 1; return strlen(t); }
F size_t size_of_bytes(uint32_t *w, const uint8_t *s, size_t n) { NN(w); NN(s); R(s, n); *w = 1; return n; }
F size_t size_of_words(uint8_t *w, const uint32_t *s, size_t n) { NN(w); NN(s); R(s, n); *w = 1; return n; }
F size_t size_of_maybe(uint8_t *w, uint64_t *s, size_t n) { NN(w); if (s) R(s, n); *w = 1; return s ? n : 0; }
F size_t end_of_bytes(uint32_t *w, const uint8_t *s, size_t n) { NN(w); NN(s); R(s, n); *w = 1; return n; }
F size_t end_of_words(uint8_t *w, uint32_t *s, size_t n) { NN(w); NN(s); R(s, n); *w = 1; return n; }
F size_t total_into(const uint32_t *s, size_t n, uint32_t *o) { NN(s); NN(o); R(s, n); L(s, n, o, 1); *o = 77; return n; }
F void split_into(uint32_t *l, uint32_t *h, uint32_t x) { NN(l); NN(h); L(l, 1, h, 1); *l = x % 1000; *h = x / 1000; }
F size_t seal(uint32_t *t, const uint32_t *s, size_t n) { NN(t); NN(s); R(s, n); L(t, 2, s, n); t[1] = 88; return n; }
F void mirror(const uint32_t *f, uint32_t *t) { NN(f); NN(t); L(f, 1, t, 1); *t = *f; }
F size_t align_words(uint8_t *w, const uint32_t *s, size_t n) { NN(w); NN(s); R(s, n); *w = 1; return n; }
F bool align_value(uint8_t *w, const uint64_t *v) { NN(w); if (v) R(v, 1); *w = 1; return v != NULL; }
F void align_out(uint8_t *w, int16_t *o) { NN(w); NN(o); R(o, 1); *w = 1; *o = -3; }
F uint32_t align_block(uint8_t *w, const uint32_t *b) { NN(w); NN(b); R(b, 2); *w = 1; return b[1]; }
F size_t text_copy(const char *s, uint8_t *d, size_t n) { NN(d); if (!s) { if (n) d[0] = 0; return 0; } size_t k = strlen(s); if (n) { size_t m = k < n - 1 ? k : n - 1; memcpy(d, s, m); d[m] = 0; } return k; }
F bool hex_encode(const uint8_t *s, size_t n, uint8_t *t, size_t tn, size_t *w) { NN(s); NN(t); NN(w); *w = 0; if (tn / 2 < n) return false; for (size_t i = 0; i < n; i++) { t[2 * i] = (uint8_t)"0123456789abcdef"[s[i] >> 4]; t[2 * i + 1] = (uint8_t)"0123456789abcdef"[s[i] & 15]; } *w = 2 * n; return true; }
F uint8_t parse_u32(const char *s, uint32_t *v) { NN(v); if (!s) return 1; if (!*s) return 2; uint64_t a = 0; for (; *s; s++) { if (*s < '0' || *s > '9') return 2; a = a * 10 + (uint64_t)(*s - '0'); if (a > UINT32_MAX) return 3; } *v = (uint32_t)a; return 0; }
F uint32_t adler32(const uint8_t *s, size_t n) { NN(s); uint32_t a = 1, b = 0; while (n--) { a = (a + *s++) % 65521; b = (b + a) % 65521; } return b << 16 | a; }
F bool ring_push(uint8_t *b, size_t n, const size_t *h, size_t *c, uint8_t x) { NN(b); NN(h); NN(c); if (*h >= n || *c >= n) return false; b[(*h + *c) % n] = x; ++*c; return true; }
F bool ring_pop(const uint8_t *b, size_t n, size_t *h, size_t *c, uint8_t *o) { NN(b); NN(h); NN(c); NN(o); if (*h >= n || !*c || *c > n) return false; *o = b[*h]; *h = (*h + 1) % n; --*c; return true; }
#endif
