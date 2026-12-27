#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct reader { const char *s; size_t at, end; };
static void skip(struct reader *r) { while (r->at < r->end && strchr(" \t\r\n", r->s[r->at]) && r->s[r->at]) r->at++; }
static bool take(struct reader *r, char c) { if (r->at < r->end && r->s[r->at] == c) { r->at++; return true; } return false; }
static bool digits(struct reader *r) { size_t from = r->at; while (r->at < r->end && isdigit((unsigned char)r->s[r->at])) r->at++; return r->at > from; }
static bool string(struct reader *r) {
    if (!take(r, '"')) return false;
    while (r->at < r->end) {
        unsigned char c = (unsigned char)r->s[r->at++];
        if (c == '"') return true;
        if (c < 32) return false;
        if (c == '\\') {
            if (r->at == r->end) return false;
            c = (unsigned char)r->s[r->at++];
            if (c == 'u') { for (int i = 0; i < 4; i++) if (r->at == r->end || !isxdigit((unsigned char)r->s[r->at++])) return false; }
            else if (!c || !strchr("\"\\/bfnrt", c)) return false;
        }
    }
    return false;
}
static bool number(struct reader *r) {
    take(r, '-');
    if (!take(r, '0') && !digits(r)) return false;
    if (take(r, '.') && !digits(r)) return false;
    if (take(r, 'e') || take(r, 'E')) { if (!take(r, '+')) take(r, '-'); return digits(r); }
    return true;
}
static bool word(struct reader *r, const char *w) { size_t n = strlen(w); if (r->end - r->at < n || memcmp(r->s + r->at, w, n)) return false; r->at += n; return true; }
static bool value(struct reader *r) {
    skip(r);
    if (r->at == r->end) return false;
    bool ok;
    switch (r->s[r->at]) {
    case '{':
        r->at++; skip(r);
        if (take(r, '}')) { ok = true; break; }
        do { skip(r); if (!string(r)) return false; skip(r); if (!take(r, ':') || !value(r)) return false; } while (take(r, ','));
        ok = take(r, '}'); break;
    case '[':
        r->at++; skip(r);
        if (take(r, ']')) { ok = true; break; }
        do { if (!value(r)) return false; } while (take(r, ','));
        ok = take(r, ']'); break;
    case '"': ok = string(r); break;
    case 't': ok = word(r, "true"); break;
    case 'f': ok = word(r, "false"); break;
    case 'n': ok = word(r, "null"); break;
    default: ok = number(r);
    }
    skip(r);
    return ok;
}
bool json_ok(const char *s, size_t n) { struct reader r = { s, 0, n }; return value(&r) && r.at == n; }
