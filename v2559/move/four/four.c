/* 4つの版（C0、C1、P1、P2）に、同じ種の同じ入力を渡し、C0と全部の出力を比べる。
     four SEED COUNT [LONG]     違いがあれば、版と入力を書いて1で終わる。止まった版は、番号を PROGRESS（環境変数）のファイルに残す
   入力は、文法から作る、1文字を変える、途中で切る、の3つ。解析は、1回で渡す形と、少しずつ伸ばして last_len を渡す形。
   復号は、1回で渡す形と、切って渡す形。LONG は、10万バイトを超える入力の組の数（既定は200。0なら流さない）。どの版も、入力とちょうど同じ大きさの領域を読む。 */
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "picohttpparser.h"
#ifndef VERSIONS
#define VERSIONS X(c0_) X(c1_) X(p1_) X(p2_)
#endif
#define X(v) \
	int v##phr_parse_request(const char *, size_t, const char **, size_t *, const char **, size_t *, int *, struct phr_header *, size_t *, size_t); \
	int v##phr_parse_response(const char *, size_t, int *, int *, const char **, size_t *, struct phr_header *, size_t *, size_t); \
	int v##phr_parse_headers(const char *, size_t, struct phr_header *, size_t *, size_t); \
	ssize_t v##phr_decode_chunked(struct phr_chunked_decoder *, char *, size_t *); \
	int v##phr_decode_chunked_is_in_data(struct phr_chunked_decoder *);
VERSIONS
#undef X
static const struct version {
	const char *name;
	__typeof__(phr_parse_request) *request; __typeof__(phr_parse_response) *response; __typeof__(phr_parse_headers) *headers;
	__typeof__(phr_decode_chunked) *decode; __typeof__(phr_decode_chunked_is_in_data) *in_data;
} versions[] = {
#define X(v) {#v, v##phr_parse_request, v##phr_parse_response, v##phr_parse_headers, v##phr_decode_chunked, v##phr_decode_chunked_is_in_data},
	VERSIONS
#undef X
};
enum { N = sizeof versions / sizeof *versions, CAP = 12, MOST = 600000 };
static size_t most = 6000; /* 長い組の時だけ MOST まで */
static uint64_t seed, step;
static uint32_t rnd(uint32_t n) { seed ^= seed << 13; seed ^= seed >> 7; seed ^= seed << 17; return (uint32_t)((seed >> 20) % n); }
static char s[MOST + 64]; static size_t n;
static unsigned long results[2][3], beyond, full;
static FILE *progress;
static void add(const char *t, size_t k) { if (n + k <= most) { memcpy(s + n, t, k); n += k; } }
#define PICK(...) do { static const char *const t_[] = {__VA_ARGS__}; const char *p_ = t_[rnd(sizeof t_ / sizeof *t_)]; add(p_, strlen(p_)); } while (0)
static bool tidy; /* 改行をいつも CR LF にする組 */
static void eol(void) { if (tidy) add("\r\n", 2); else PICK("\r\n", "\r\n", "\r\n", "\n"); }
static void text(uint32_t most, const char *from)
{
	for (uint32_t k = rnd(most + 1); k; k--) { char c = rnd(40) ? from[rnd((uint32_t)strlen(from))] : (char)(128 + rnd(128)); add(&c, 1); }
}
static void lines(void)
{
	bool first = true;
	for (uint32_t k = rnd(3) ? rnd(6) : rnd(CAP + 3); k; k--, first = false) {
		if ((first && rnd(20)) || rnd(5)) { if (rnd(40)) add("x", 1); for (uint32_t k = rnd(rnd(9) ? 12 : 90); k; k--) add(&"abcXYZ0189-_~|!#^`"[rnd(18)], 1); if (rnd(30)) add(":", 1); else PICK(" :", "", ";"); PICK("", " ", "\t ", "  "); } else PICK(" ", "\t", " \t");
		text(rnd(6) ? 20 : 200, "abc xyz/;=,\t(){}\"<>@~"); PICK("", "", " ", "\t", " \t ");
		eol();
	}
	eol();
}
static void message(int kind)
{
	n = 0;
	if (kind == 0) {
		if (rnd(20)) PICK("", "", "", "\r\n", "\n"); else PICK("\r", "\n\n"); if (rnd(20)) PICK("GET", "POST", "M-SEARCH"); else PICK("", "G(T"); if (rnd(20)) PICK(" ", " ", "  "); else add("\t", 1); if (rnd(20)) PICK("/", "*");  text(rnd(5) ? 12 : 300, "/abc?&=%20.-_~\"<|");
		PICK(" ", " ", " ", "   "); if (rnd(12)) PICK("HTTP/1.0", "HTTP/1.1"); else PICK("HTTP/2.0", "HTTP/1.", "HTTP/1.x", "http/1.1"); eol();
	} else if (kind == 1) {
		if (rnd(20)) PICK("HTTP/1.0", "HTTP/1.1", "HTTP/1.9"); else add("HTTP/3", 6); if (rnd(20)) PICK(" ", " ", "   "); if (rnd(12)) PICK("200", "404", "599", "000"); else PICK("20", "2x0", "20x", "2000"); if (rnd(12)) { if (rnd(4)) { PICK(" ", " ", "  "); text(20, "OK not found\t"); } } else text(9, "\tab "); eol();
	}
	lines();
	if (!rnd(4)) text(20, "body GET /\r\n");
}
static void body(void)
{
	n = 0;
	for (uint32_t k = rnd(6); k; k--) {
		uint32_t size = 1 + (rnd(12) ? rnd(40) : rnd(700));
		char t[40]; int l = snprintf(t, sizeof t, rnd(2) ? "%x" : rnd(2) ? "%X" : "%05x", size);
		add(t, (size_t)l); if (!rnd(3)) { PICK(";", " ", " ;"); text(12, "name=\"val\r "); } eol();
		for (uint32_t i = 0; i < size; i++) { char c = (char)rnd(256); add(&c, 1); }
		if (tidy) add("\r\n", 2); else PICK("\r\n", "\r\n", "\r\n", "\n", "\r\r\n"); if (!rnd(30)) add("x", 1);
	}
	if (rnd(8)) PICK("0", "0", "000", "0000000000000000"); else PICK("00000000000000000", "ffffffffffffffff", "fffffffffffffffff", ""); if (!rnd(4)) text(8, "; ab"); eol();
	for (uint32_t k = rnd(3); k; k--) { text(1, "ab"); text(10, "ab: \r"); eol(); }
	if (rnd(3)) eol();
	if (!rnd(3)) text(30, "GET / HTTP/1.1\r\n");
}
static void damage(void)
{
	for (uint32_t k = rnd(3) ? 0 : 1 + rnd(3); k && n; k--) {
		size_t at = rnd((uint32_t)n); static const char odd[] = " \t\r\n:0;\177\0";
		char c = rnd(3) ? odd[rnd(sizeof odd)] : (char)rnd(256);
		if (rnd(3)) s[at] = c;
		else if (rnd(2)) { memmove(s + at, s + at + 1, n - at - 1); n--; }
		else if (n < most) { memmove(s + at + 1, s + at, n - at); s[at] = c; n++; }
	}
}
static void fill(char c, size_t k) { if (n + k <= most) { memset(s + n, c, k); n += k; } }
/* 長い本文：塊の中身が全体の1割から4割 */
static void long_body(void)
{
	n = 0;
	size_t whole = 90000 + rnd(300000), data = 1 + rnd(rnd(2) ? 4 : 60), extra = data * (2 + rnd(5)); char t[40];
	while (n < whole) {
		size_t k = 1 + rnd((uint32_t)data * 2);
		add(t, (size_t)snprintf(t, sizeof t, "%zx;", k)); fill('e', rnd((uint32_t)extra * 2)); add("\r\n", 2); fill('d', k); add("\r\n", 2);
	}
	if (rnd(3)) { add("0\r\n", 3); if (rnd(2)) { add("a: ", 3); fill('t', rnd(150000)); add("\r\n", 2); } add("\r\n", 2); }
}
/* 塊1つ（中身 data バイト）の後に、終わらない拡張。中身でないバイトが、ちょうど extra になる */
static void edge_body(size_t data, size_t extra)
{
	char t[40]; n = 0;
	if (data) { add(t, (size_t)snprintf(t, sizeof t, "%zx\r\n", data)); extra -= n + 2; fill('d', data); add("\r\n", 2); }
	add("1;", 2); fill('e', extra - 2);
}
static void differ(const char *who, const char *what, const char *in, size_t len, size_t a, size_t b)
{
	printf("DIFFERENT %s %s step %llu len %zu, %zu, %zu: ", who, what, (unsigned long long)step, len, a, b);
	if (len > 3000) { printf("(初めの3000バイト) "); len = 3000; }
	for (size_t i = 0; i < len; i++) printf(in[i] > 31 && in[i] < 127 && in[i] != '\\' ? "%c" : "\\%03o", (unsigned char)in[i]);
	puts(""); exit(1);
}
struct out { int result, minor, status; const char *a, *b; size_t la, lb, count; struct phr_header h[CAP + 1]; };
static int parse(int kind, size_t len, size_t cap, size_t last)
{
	char *in = malloc(len ? len : 1); struct out first, o;
	memcpy(in, s, len);
	const char *give = len || rnd(2) ? in : NULL; /* 長さ0では、NULL も渡す */
	for (int v = 0; v < N; v++) {
		memset(&o, 0x5a, sizeof o); o.count = cap;
		const struct version *f = &versions[v];
		if (progress) { rewind(progress); fprintf(progress, "%-3s parse %d step %llu   ", f->name, kind, (unsigned long long)step); fflush(progress); }
		o.result = kind == 0 ? f->request(give, len, &o.a, &o.la, &o.b, &o.lb, &o.minor, o.h, &o.count, last)
		         : kind == 1 ? f->response(give, len, &o.minor, &o.status, &o.a, &o.la, o.h, &o.count, last) : f->headers(give, len, o.h, &o.count, last);
		if (memcmp(in, s, len)) differ(f->name, "changed its input", in, len, cap, last);
		if (o.count > cap) differ(f->name, "too many headers", in, len, cap, last);
		for (size_t i = cap; i <= CAP; i++) for (size_t k = 0; k < sizeof o.h[0]; k++) if (((unsigned char *)&o.h[i])[k] != 0x5a) differ(f->name, "wrote beyond the array", in, len, cap, last);
		if (!v) { first = o; continue; }
		if (memcmp(&o, &first, offsetof(struct out, h)) || memcmp(o.h, first.h, o.count * sizeof *o.h)) differ(f->name, kind == 0 ? "request" : kind == 1 ? "response" : "headers", in, len, cap, last);
		beyond += memcmp(o.h, first.h, sizeof o.h) != 0;
	}
	results[0][first.result < 0 ? -first.result : 0]++; full += first.result == -1 && first.count == cap;
	free(in);
	return first.result;
}
/* 上流 3665241 が足した欄。続きがある時だけ比べる（終わった後の中身は使われない） */
static bool totals(const struct phr_chunked_decoder *a, const struct phr_chunked_decoder *b)
{
#ifdef HAS_TOTALS
	return a->_total_read != b->_total_read || a->_total_overhead != b->_total_overhead;
#else
	(void)a; (void)b; return false;
#endif
}
static void decode(bool trailer, uint32_t piece)
{
	struct phr_chunked_decoder d[N]; memset(d, 0, sizeof d);
	for (int v = 0; v < N; v++) d[v].consume_trailer = trailer;
	for (size_t at = 0;;) {
		size_t len = piece ? rnd(piece) : n, size0 = 0; if (len > n - at) len = n - at;
		char *b[N]; ssize_t r0 = 0;
		for (int v = 0; v < N; v++) {
			size_t size = len; b[v] = malloc(len ? len : 1); memcpy(b[v], s + at, len);
			if (progress) { rewind(progress); fprintf(progress, "%-3s decode step %llu   ", versions[v].name, (unsigned long long)step); fflush(progress); }
			ssize_t r = versions[v].decode(&d[v], b[v], &size);
			int in = !!versions[v].in_data(&d[v]);
			if (!v) { r0 = r; size0 = size; continue; }
			size_t seen = size0 + (r0 > 0 ? (size_t)r0 : 0); /* 復号した所と、残り */
			if (r != r0 || size != size0 || memcmp(b[v], b[0], seen) || d[v].bytes_left_in_chunk != d[0].bytes_left_in_chunk || d[v]._hex_count != d[0]._hex_count
			    || d[v]._state != d[0]._state || d[v].consume_trailer != d[0].consume_trailer || (r == -2 && totals(&d[v], &d[0])) || in != !!versions[0].in_data(&d[0])) differ(versions[v].name, "decode", s, n, at, len);
		}
		for (int v = 0; v < N; v++) free(b[v]);
		results[1][r0 < 0 ? -r0 : 0]++; at += len;
		if (r0 != -2 || (at == n && len == 0) || (!piece && at == n)) return; /* 終わりか誤りの後は、契約の外 */
		if (at == n) return;
	}
}
int main(int argc, char **argv)
{
	uint64_t first = argc > 1 ? strtoull(argv[1], NULL, 0) : 2559, count = argc > 2 ? strtoull(argv[2], NULL, 0) : 200000, longs = argc > 3 ? strtoull(argv[3], NULL, 0) : 200;
	if (getenv("PROGRESS")) progress = fopen(getenv("PROGRESS"), "w");
	for (step = 0; step < count; step++) {
		seed = (first * 1000003 + step) * 0x9E3779B97F4A7C15ull | 1; rnd(2); rnd(2);
		int kind = (int)rnd(3);
		message(kind); damage();
		size_t cap = rnd(2) ? CAP : rnd(CAP + 1), whole = n;
		parse(kind, whole, cap, 0);
		parse(kind, whole, CAP, 0);
		parse(kind, rnd((uint32_t)whole + 1), cap, 0);
		/* 少しずつ届く形：前の長さを last_len に */
		for (size_t len = 0, last = 0; len < whole;) {
			len += 1 + rnd(rnd(3) ? 30 : 3); if (len > whole) len = whole;
			if (parse(kind, len, cap, last) != -2) break;
			last = len;
		}
		body(); damage();
		bool trailer = rnd(2);
		decode(trailer, 0); decode(trailer, 2 + rnd(40));
	}
	printf("same: %llu steps; parsed %lu (>=0 %lu, -1 %lu of them full %lu, -2 %lu); decoded %lu (>=0 %lu, -1 %lu, -2 %lu); unfinished headers differ %lu\n", (unsigned long long)count,
	       results[0][0] + results[0][1] + results[0][2], results[0][0], results[0][1], full, results[0][2], results[1][0] + results[1][1] + results[1][2], results[1][0], results[1][1], results[1][2], beyond);
	/* 上流 a875a01 の後は、LF だけの改行が早く断られて、奥まで届かない。そろえた改行の本文を足す */
	tidy = true; memset(results, 0, sizeof results);
	for (step = 0; step < count / 2; step++) {
		seed = (first * 1000081 + step) * 0x9E3779B97F4A7C15ull | 1; rnd(2); rnd(2);
		body(); if (!rnd(3)) damage();
		bool trailer = rnd(2);
		decode(trailer, 0); decode(trailer, 2 + rnd(40));
	}
	tidy = false;
	printf("same: %llu bodies with CR LF; decoded (>=0 %lu, -1 %lu, -2 %lu)\n", (unsigned long long)count / 2, results[1][0], results[1][1], results[1][2]);
	if (!longs) return 0;
	/* 10万バイトを超える入力。上流 3665241 が、大きさと割合の境目を持つ */
	most = MOST; memset(results, 0, sizeof results); full = 0;
	for (step = 0; step < longs; step++) {
		seed = (first * 1000033 + step) * 0x9E3779B97F4A7C15ull | 1; rnd(2); rnd(2);
		long_body(); bool trailer = rnd(2);
		decode(trailer, 0); decode(trailer, 2 + rnd(20000)); decode(trailer, 2 + rnd(300));
		int kind = (int)rnd(3); message(kind); size_t at = n;
		if (at > 4) { size_t k = 100000 + rnd(200000); memmove(s + at / 2 + k, s + at / 2, at - at / 2); memset(s + at / 2, 'v', k); n = at + k; }
		parse(kind, n, CAP, 0); parse(kind, n, CAP, n / 2); parse(kind, n > 2 ? n - rnd(3) : n, CAP, 0);
	}
	for (size_t extra = 102397; extra <= 102403; extra++) for (size_t data = 0; data <= 34135; data += 34130 / 2) { edge_body(data, extra); decode(false, 0); decode(false, 30000); }
	for (size_t extra = 102400; extra <= 240000; extra += 45001) for (size_t data = extra / 3 - 5; data <= extra / 3 + 5; data++) { edge_body(data, extra); decode(false, 0); decode(false, 30000); }
	printf("same: %llu long steps and the edges; parsed (>=0 %lu, -1 %lu, -2 %lu); decoded (>=0 %lu, -1 %lu, -2 %lu)\n", (unsigned long long)longs,
	       results[0][0], results[0][1], results[0][2], results[1][0], results[1][1], results[1][2]);
}
