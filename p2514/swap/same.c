/* The generated entry of each core against the hand-written one that passed the
 * upstream tests (core-swap/swap/N/pank.diff), on the same random inputs. */
#include <assert.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "old/c31_ok.c"
#include "old/c35_ok.c"
#include "old/c61_ok.c"
#include "old/c69_ok.c"
#include "old/c71_ok.c"
#include "old/c133_ok.c"
#include "old/wccore.c"
#include "old/d187_ok_check.c"
#include "old/d195_ok.c"
#include "old/d307_ok.c"
#include "generated/c31.h"
#include "generated/c35.h"
#include "generated/c61.h"
#include "generated/c69.h"
#include "generated/c71.h"
#include "generated/c133.h"
#include "generated/c163.h"
#include "generated/c187.h"
#include "generated/c195.h"
#include "generated/c307.h"

static uint64_t state = 1;
static uint64_t pick(uint64_t n)
{
    state ^= state << 13, state ^= state >> 7, state ^= state << 17;
    return state % n;
}
/* NULL, or words of the kind that the functions look for */
static const char *text(char *to)
{
    static const char *const words[] = {"no", "ext4", "xfs", ",", "EXT4", "never", "false", "all", "now", "x", "", "no"};
    if (!pick(6)) return NULL;
    *to = 0;
    for (uint64_t i = pick(6); i--;) strcat(to, words[pick(12)]);
    return to;
}
#define SPAN(type, name, s) type name = {.tag = 1}; if (s) name.tag = 2, name.some.data = (const uint8_t *)(s), name.some.length = strlen(s)

int main(void)
{
    static int16_t primes[675];
    for (int i = 0; i < 675; ++i) primes[i] = (int16_t)(3 + 7 * i);
    bool print[256], space[256];
    for (int i = 0; i < 256; ++i) print[i] = pick(2), space[i] = pick(2);
    long hits[11] = {0};
    for (int k = 0; k < 2000000; ++k) {
        char b1[64], b2[64];
        bool f[4] = {pick(2), pick(2), pick(2), pick(2)};
        uint32_t u = (uint32_t)pick(pick(3) ? 20 : 3000000), g = (uint32_t)pick(20), l = (uint32_t)pick(9);
        assert(pank_blanks(f[0], f[1], f[2], f[3], u, g, l) == blanks(f[0], f[1], f[2], f[3], u, g, l));
        const char *s = text(b1), *t = text(b2);
        { SPAN(pk_c35_ok_type_11, v, s); uint8_t r = value_kind(s); assert(pank_value_kind(v) == r); ++hits[r]; }
        assert(pank_has_data(l) == has_data(l));
        { SPAN(pk_c69_ok_type_11, x, s); SPAN(pk_c69_ok_type_11, y, t); bool r = match_fstype_core(s, t); assert(pank_match_fstype(x, y) == r); hits[4] += r; }
        { pk_c71_ok_type_10 a = {pick(3)}; size_t w = a.f0, c = pick(99), n = pick(3); uint8_t kind = (uint8_t[]){0, 8, 9, 13}[pick(4)];
          assert(pank_adjust_column(&a, c, kind, n) == adjust_column_core(&w, c, kind, n) && a.f0 == w); }
        { uint32_t c = pick(2) ? (uint32_t)pick(200) : UINT32_MAX - (uint32_t)pick(4); assert(pank_is_char(c) == is_char(c)); }
        { pk_wccore_type_12 o = {0, 0}; bool p = 0, w = 0; uint32_t c = (uint32_t)pick(400); bool one = pick(2);
          bool r = byte_class(print, space, c, one, &p, &w);
          assert(pank_byte_class((const pk_wccore_type_11 *)print, (const pk_wccore_type_11 *)space, c, one, &o) == r && o.f0 == p && o.f1 == w); hits[5] += r; }
        { uint8_t m1[8] = {0}, m2[8] = {0}, ch[4] = {1, 2, 3, 4}; size_t used = pick(10), col = pick(12), cn = pick(5), bn = pick(9), w = pick(3), next = 8; bool pb = pick(2);
          pk_d187_ok_check_type_12 st = {used, col};
          uint8_t r = blank(&used, &col, m1, bn, ch, cn, w, next, pb);
          assert(pank_blank(&st, (pk_d187_ok_check_write_span_type_6){m2, bn}, (pk_d187_ok_check_read_span_type_6){ch, cn}, w, next, pb) == r);
          assert(st.f0 == used && st.f1 == col && !memcmp(m1, m2, 8)); ++hits[6 + (r == 3)]; }
        { SPAN(pk_d195_ok_type_11, d, s); assert(pank_reply(d) == reply(s)); }
        { size_t i = pick(700); uint64_t t0 = pick(30000000); bool r = past_root(primes, i, t0); assert(pank_past_root((const pk_d307_ok_type_13 *)primes, i, t0) == r); hits[8] += r; }
    }
    for (int i = 0; i < 9; ++i) printf("%ld ", hits[i]);
    puts("same");
    return 0;
}
