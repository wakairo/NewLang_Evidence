/* spans.nl by hand in C: the same functions and the same order of work, with no
 * checks and no copy at the entry. WHOLE: read and write whole tokens, as spans.nl
 * does. Without it: only the field that is needed, as the original does. */
#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>
#define JSMN_HEADER
#include "../jsmn/orig.h"
typedef jsmn_parser P; typedef jsmntok_t T;
typedef struct { const uint8_t *p; size_t n; } S;
static int last(const P *p) { return (int)p->toknext - 1; }
static uint8_t char_at(S js, unsigned pos) { return pos < js.n ? js.p[pos] : 0; }
#ifdef WHOLE
static T tok_at(const T *t, int i) { return t[i]; }
static void add_size(T *t, int i) { T x = tok_at(t, i); x.size++; t[i] = x; }
#define AT(t, i) tok_at(t, i)
static bool is_open(T t) { return t.start != -1 && t.end == -1; }
#else
static void add_size(T *t, int i) { t[i].size++; }
#define AT(t, i) (t)[i]
#define is_open(x) ((x).start != -1 && (x).end == -1)
#endif
static bool is_container(unsigned k) { return k == 1 || k == 2; }
static int alloc(P *p, T *t, size_t n) { unsigned next = p->toknext; if (next >= n) return -1; p->toknext = next + 1;
#ifdef WHOLE
	T x = tok_at(t, (int)next); t[next] = (T){x.type, -1, -1, 0};
#else
	t[next].start = t[next].end = -1; t[next].size = 0;
#endif
	return (int)next; }
static void fill(T *t, int i, unsigned k, int a, int b) { t[i] = (T){k, a, b, 0}; }
static bool ends(uint8_t c) { return c == ':' || c == '\t' || c == '\r' || c == '\n' || c == ' ' || c == ',' || c == ']' || c == '}'; }
static uint8_t scan(P *p, S js) { for (;;) { uint8_t c = char_at(js, p->pos); if (!c) return 1; if (ends(c)) return 0; if (c < 32 || c >= 127) return 2; p->pos++; } }
static int primitive(P *p, S js, T *t, size_t n)
{
	unsigned start = p->pos; uint8_t e = scan(p, js);
	if (e == 2) { p->pos = start; return -2; }
	if (!t) { p->pos--; return 0; }
	int i = alloc(p, t, n); if (i < 0) { p->pos = start; return -1; }
	fill(t, i, 8, (int)start, (int)p->pos); p->pos--; return 0;
}
static bool is_hex(uint8_t c) { return (c >= 48 && c <= 57) || (c >= 65 && c <= 70) || (c >= 97 && c <= 102); }
static bool is_escape(uint8_t c) { return c == 34 || c == 47 || c == 92 || c == 98 || c == 102 || c == 114 || c == 110 || c == 116; }
static bool skip_hex(P *p, S js) { for (int i = 0; i < 4; i++) { uint8_t c = char_at(js, p->pos); if (!c) return true; if (!is_hex(c)) return false; p->pos++; } return true; }
static int string(P *p, S js, T *t, size_t n)
{
	unsigned start = p->pos; p->pos++;
	for (;; p->pos++) {
		uint8_t c = char_at(js, p->pos);
		if (!c) { p->pos = start; return -3; }
		if (c == 34) { if (!t) return 0; int i = alloc(p, t, n); if (i < 0) { p->pos = start; return -1; } fill(t, i, 4, (int)start + 1, (int)p->pos); return 0; }
		if (c == 92 && (size_t)p->pos + 1 < js.n) {
			p->pos++; uint8_t e = char_at(js, p->pos);
			if (!is_escape(e)) { if (e != 117) { p->pos = start; return -2; } p->pos++; if (!skip_hex(p, js)) { p->pos = start; return -2; } p->pos--; }
		}
	}
}
static int find_open(const T *t, int i) { for (; i >= 0; i--) if (is_open(AT(t, i))) return i; return -1; }
static int open_(P *p, T *t, size_t n, unsigned k)
{
	int i = alloc(p, t, n); if (i < 0) return -1;
	if (p->toksuper != -1) add_size(t, p->toksuper);
#ifdef WHOLE
	T x = tok_at(t, i); t[i] = (T){k, (int)p->pos, x.end, x.size};
#else
	t[i].type = k; t[i].start = (int)p->pos;
#endif
	p->toksuper = last(p); return 0;
}
static int close_(P *p, T *t, unsigned k)
{
	int i = find_open(t, last(p)); if (i == -1) return -2;
	if (AT(t, i).type != k) return -2;
#ifdef WHOLE
	T x = tok_at(t, i); x.end = (int)p->pos + 1; t[i] = x;
#else
	t[i].end = (int)p->pos + 1;
#endif
	p->toksuper = find_open(t, i); return 0;
}
static void comma(P *p, T *t)
{
	if (p->toksuper == -1 || is_container(AT(t, p->toksuper).type)) return;
	for (int i = last(p); i >= 0; i--) if (is_container(AT(t, i).type) && is_open(AT(t, i))) { p->toksuper = i; return; }
}
static void done(P *p, T *t) { if (t && p->toksuper != -1) add_size(t, p->toksuper); }
void jsmn_init(P *p) { p->pos = p->toknext = 0; p->toksuper = -1; }
int jsmn_parse(P *q, const char *s, const size_t len, T *t, const unsigned int n)
{
	P local = *q, *p = &local; S js = {(const uint8_t *)s, len}; int count = (int)p->toknext, r;
	for (;; p->pos++) {
		uint8_t c = char_at(js, p->pos);
		if (!c) { r = t && find_open(t, last(p)) != -1 ? -3 : count; break; }
		if (c == '{' || c == '[') { r = t ? open_(p, t, n, c == '{' ? 1 : 2) : 0; if (r < 0) break; count++; continue; }
		if (c == '}' || c == ']') { r = t ? close_(p, t, c == '}' ? 1 : 2) : 0; if (r < 0) break; continue; }
		if (c == '"') { r = string(p, js, t, n); if (r < 0) break; done(p, t); count++; continue; }
		if (c == '\t' || c == '\r' || c == '\n' || c == ' ') continue;
		if (c == ':') { p->toksuper = last(p); continue; }
		if (c == ',') { if (t) comma(p, t); continue; }
		r = primitive(p, js, t, n); if (r < 0) break;
		done(p, t); count++;
	}
	*q = local;
	return r;
}
