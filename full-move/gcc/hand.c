/* p2.nl, written by hand in C: the same functions, positions, tests and results, and the
 * same entry_p2.c in front. Only the parser; the decoder is not here. */
#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>
#include "phr_out.h"
#ifndef INLINE
#define INLINE
#endif
typedef struct { const uint8_t *p; size_t n; } span;
enum { AT_ = 1, PARTIAL, WRONG };
typedef struct { TAG tag; size_t at; } step;
#ifdef DIRECT
typedef struct { size_t *num; const char **m; size_t *ml; const char **p; size_t *pl; const char **g; size_t *gl; int *minor, *status; } message;
#else
typedef struct { size_t num; bool ms; size_t m, ml; bool ps; size_t p, pl; bool gs; size_t g, gl; int32_t minor, status; } message;
#endif
#ifdef DIRECT
#define PUT(f, v) (*m->f = (v))
#define TEXT_AT(s, f, l, at, n) (*m->f = (const char *)b.p + (at), *m->l = (n))
#else
#define PUT(f, v) (m->f = (v))
#define TEXT_AT(s, f, l, at, n) (m->s = true, m->f = (at), m->l = (n))
#endif
#define AT(x) ((step){AT_, (x)})
#define END(t) ((step){(t), 0})
#define GET(v, e) do { step s_ = (e); if (s_.tag != AT_) return s_; v = s_.at; } while (0)
static INLINE bool blank(uint8_t c) { return c == ' ' || c == '\t'; }
static INLINE bool plain(uint8_t c) { return c >= 32 && c <= 126; }
static INLINE step expect(span b, size_t at, uint8_t c) { if (at < b.n) return b.p[at] == c ? AT(at + 1) : END(WRONG); return END(PARTIAL); }
static INLINE step line_end(span b, size_t at) { if (at >= b.n) return END(PARTIAL); return b.p[at] == 13 ? expect(b, at + 1, 10) : expect(b, at, 10); }
static INLINE step skip_spaces(span b, size_t at) { for (;; at++) { if (at >= b.n) return END(PARTIAL); if (b.p[at] != ' ') return AT(at); } }
static INLINE step skip_blanks(span b, size_t at) { for (;; at++) { if (at >= b.n) return END(PARTIAL); if (!blank(b.p[at])) return AT(at); } }
static INLINE size_t token_end(span b, size_t at, const uint8_t *t) { for (;; at++) { if (at >= b.n) return at; if (!t[b.p[at]]) return at; } }
static INLINE size_t target_end(span b, size_t at) { for (;; at++) { if (at >= b.n) return at; uint8_t c = b.p[at]; if (!(c > 32 && c != 127)) return at; } }
static INLINE size_t plain_run(span b, size_t at)
{
	if (at >= b.n || b.n - at < 8) return 0;
	const uint8_t *w = b.p + at;
	for (size_t i = 0; i < 8; i++) if (!plain(w[i])) return i;
	return 8;
}
static INLINE size_t text_end(span b, size_t start)
{
	for (;;) {
#ifndef NO_BRANCHES
		if (start > b.n) return start;
#endif
		size_t run = plain_run(b, start);
#ifndef NO_BRANCHES
		if (run > b.n - start) return start;
#endif
		size_t at = start + run;
		if (run == 8) { start = at; continue; }
		if (at >= b.n) return at;
		uint8_t c = b.p[at];
		if (plain(c) || c == 9 || c >= 128) start = at + 1; else return at;
	}
}
static INLINE size_t trim_end(span b, size_t start, size_t end)
{
#ifndef NO_BRANCHES
	if (end > b.n) return end;
#endif
	for (;;) { if (end <= start) return end; if (!blank(b.p[end - 1])) return end; end--; }
}
static INLINE step is_complete(span b, size_t last)
{
	size_t at = last < 3 ? 0 : last - 3; bool after = false;
	for (;;) {
		if (at >= b.n) return END(PARTIAL);
		uint8_t c = b.p[at];
		if (c != 13 && c != 10) { at++; after = false; continue; }
		size_t next; GET(next, line_end(b, at));
		if (after) return AT(next);
		at = next; after = true;
	}
}
static INLINE step version(span b, size_t at, message *m)
{
	if (at >= b.n || b.n - at < 9) return END(PARTIAL);
	const uint8_t *v = b.p + at;
	if (!(v[0] == 'H' && v[1] == 'T' && v[2] == 'T' && v[3] == 'P' && v[4] == '/' && v[5] == '1' && v[6] == '.')) return END(WRONG);
	if (v[7] < 48 || v[7] > 57) return END(WRONG);
	PUT(minor, v[7] - 48);
	return AT(at + 8);
}
static INLINE step status_code(span b, size_t at, message *m)
{
	if (at >= b.n || b.n - at < 4) return END(PARTIAL);
	const uint8_t *v = b.p + at;
	if (v[0] < 48 || v[0] > 57) return END(WRONG);
	int32_t s = (v[0] - 48) * 100; PUT(status, s);
	if (v[1] < 48 || v[1] > 57) return END(WRONG);
	s += (v[1] - 48) * 10; PUT(status, s);
	if (v[2] < 48 || v[2] > 57) return END(WRONG);
	PUT(status, s + v[2] - 48);
	return AT(at + 3);
}
#ifdef NO_BRANCHES
static INLINE size_t size(size_t a, size_t b) { return b - a; }
#else
static INLINE size_t size(size_t a, size_t b) { return a <= b ? b - a : 0; }
#endif
static INLINE step header_lines(span b, size_t at, const uint8_t *t, message *m, struct phr_out *h, size_t max)
{
	for (size_t i = 0;; i++) {
		if (at >= b.n) return END(PARTIAL);
		uint8_t c = b.p[at];
		if (c == 13 || c == 10) return line_end(b, at);
		if (i >= max) return END(WRONG);
		bool named = i == 0 || (c != 32 && c != 9);
		size_t name_end = named ? token_end(b, at, t) : at, value = at, next;
		if (named) {
			size_t colon; GET(colon, expect(b, name_end, ':'));
			if (name_end == at) return END(WRONG);
			GET(value, skip_blanks(b, colon));
		}
		size_t value_end = text_end(b, value);
		GET(next, line_end(b, value_end));
		phr_put_header(h, i, named, at, size(at, name_end), value, size(value, trim_end(b, value, value_end)));
		PUT(num, i + 1);
		at = next;
	}
}
static INLINE step request(span b, const uint8_t *t, message *m, struct phr_out *h, size_t max)
{
	if (b.n == 0) return END(PARTIAL);
	uint8_t c = b.p[0]; size_t method = 0, mn, path, pn, va, end, n;
	if (c == 13 || c == 10) GET(method, line_end(b, 0));
	size_t me = token_end(b, method, t); GET(mn, expect(b, me, 32));
	TEXT_AT(ms, m, ml, method, size(method, me));
	GET(path, skip_spaces(b, mn));
	size_t pe = target_end(b, path); GET(pn, expect(b, pe, 32));
	TEXT_AT(ps, p, pl, path, size(path, pe));
	GET(va, skip_spaces(b, pn));
	if (method == me || path == pe) return END(WRONG);
	GET(end, version(b, va, m)); GET(n, line_end(b, end));
	return header_lines(b, n, t, m, h, max);
}
static INLINE step response(span b, const uint8_t *t, message *m, struct phr_out *h, size_t max)
{
	size_t ve, sp, sa, se, next, msg;
	GET(ve, version(b, 0, m)); GET(sp, expect(b, ve, 32)); GET(sa, skip_spaces(b, sp)); GET(se, status_code(b, sa, m));
	size_t te = text_end(b, se); GET(next, line_end(b, te)); GET(msg, skip_spaces(b, se));
	TEXT_AT(gs, g, gl, msg, size(msg, te));
	if (msg == se && se != te) return END(WRONG);
	return header_lines(b, next, t, m, h, max);
}
#ifdef DIRECT
static const bool token_chars_[256] = {[33]=1,[35]=1,[36]=1,[37]=1,[38]=1,[39]=1,[42]=1,[43]=1,[45]=1,[46]=1,[94]=1,[95]=1,[96]=1,[124]=1,[126]=1,[48]=1,[49]=1,[50]=1,[51]=1,[52]=1,[53]=1,[54]=1,[55]=1,[56]=1,[57]=1,[65]=1,[66]=1,[67]=1,[68]=1,[69]=1,[70]=1,[71]=1,[72]=1,[73]=1,[74]=1,[75]=1,[76]=1,[77]=1,[78]=1,[79]=1,[80]=1,[81]=1,[82]=1,[83]=1,[84]=1,[85]=1,[86]=1,[87]=1,[88]=1,[89]=1,[90]=1,[97]=1,[98]=1,[99]=1,[100]=1,[101]=1,[102]=1,[103]=1,[104]=1,[105]=1,[106]=1,[107]=1,[108]=1,[109]=1,[110]=1,[111]=1,[112]=1,[113]=1,[114]=1,[115]=1,[116]=1,[117]=1,[118]=1,[119]=1,[120]=1,[121]=1,[122]=1,};
static inline int run_(int kind, const char *buf, size_t len, struct phr_header *headers, size_t max, size_t last, message m)
{
	span b = {(const uint8_t *)(buf ? buf : ""), len}; struct phr_out o = {headers, buf}; const uint8_t *t = (const uint8_t *)token_chars_; step s = AT(0);
	if (last) s = is_complete(b, last);
	if (s.tag == AT_) s = kind == 0 ? request(b, t, &m, &o, max) : kind == 1 ? response(b, t, &m, &o, max) : header_lines(b, 0, t, &m, &o, max);
	return s.tag == AT_ ? (int)s.at : s.tag == PARTIAL ? -2 : -1;
}
int phr_parse_request(const char *buf, size_t len, const char **method, size_t *method_len, const char **path, size_t *path_len, int *minor_version, struct phr_header *headers, size_t *num_headers, size_t last_len)
{
	size_t max = *num_headers; *method = NULL; *method_len = 0; *path = NULL; *path_len = 0; *minor_version = -1; *num_headers = 0;
	return run_(0, buf, len, headers, max, last_len, (message){num_headers, method, method_len, path, path_len, NULL, NULL, minor_version, NULL});
}
int phr_parse_response(const char *buf, size_t len, int *minor_version, int *status, const char **msg, size_t *msg_len, struct phr_header *headers, size_t *num_headers, size_t last_len)
{
	size_t max = *num_headers; *minor_version = -1; *status = 0; *msg = NULL; *msg_len = 0; *num_headers = 0;
	return run_(1, buf, len, headers, max, last_len, (message){num_headers, NULL, NULL, NULL, NULL, msg, msg_len, minor_version, status});
}
int phr_parse_headers(const char *buf, size_t len, struct phr_header *headers, size_t *num_headers, size_t last_len)
{
	size_t max = *num_headers; *num_headers = 0;
	return run_(2, buf, len, headers, max, last_len, (message){num_headers});
}
#else
static INLINE int32_t phr_parse_pk(uint8_t kind, const uint8_t *p, size_t n, size_t last, const uint8_t *t, struct phr_out *h, size_t max, size_t *o, int32_t *k)
{
	span b = {p, n}; message m = {.minor = -1}; step s = AT(0);
	if (last) s = is_complete(b, last);
	if (s.tag == AT_) s = kind == 0 ? request(b, t, &m, h, max) : kind == 1 ? response(b, t, &m, h, max) : header_lines(b, 0, t, &m, h, max);
	o[1] = m.num; o[2] = m.ms; o[3] = m.m; o[4] = m.ml; o[5] = m.ps; o[6] = m.p; o[7] = m.pl; o[8] = m.gs; o[9] = m.g; o[10] = m.gl; k[0] = m.minor; k[1] = m.status;
	if (s.tag == AT_) { o[0] = s.at; return 0; }
	return s.tag == PARTIAL ? -2 : -1;
}
/* Not measured. */
static int32_t phr_decode_pk(uint8_t *b, size_t n, size_t *l, bool t, uint8_t *d, uint8_t *s, size_t *z, size_t *r) { return -1; }
static bool phr_is_in_data_pk(uint8_t s) { return s == 2; }
#endif
