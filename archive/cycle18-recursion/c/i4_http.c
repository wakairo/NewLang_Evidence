#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct slice { const char *at; size_t size; };
struct request { struct slice method, path, names[32], values[32]; int headers; };
static bool line(const char **s, const char *end, struct slice *out) {
    const char *stop = memchr(*s, '\n', (size_t)(end - *s));
    if (!stop) return false;
    out->at = *s; out->size = (size_t)(stop - *s);
    if (out->size && out->at[out->size - 1] == '\r') out->size--;
    *s = stop + 1;
    return true;
}
bool parse_request(const char *s, size_t n, struct request *r) {
    const char *end = s + n; struct slice l;
    if (!line(&s, end, &l)) return false;
    const char *a = memchr(l.at, ' ', l.size);
    if (!a) return false;
    const char *b = memchr(a + 1, ' ', l.size - (size_t)(a + 1 - l.at));
    if (!b) return false;
    r->method = (struct slice){ l.at, (size_t)(a - l.at) }; r->path = (struct slice){ a + 1, (size_t)(b - a - 1) }; r->headers = 0;
    while (line(&s, end, &l)) {
        if (l.size == 0) return true;
        const char *colon = memchr(l.at, ':', l.size);
        if (!colon || r->headers == 32) return false;
        const char *v = colon + 1, *stop = l.at + l.size;
        while (v < stop && *v == ' ') v++;
        r->names[r->headers] = (struct slice){ l.at, (size_t)(colon - l.at) }; r->values[r->headers++] = (struct slice){ v, (size_t)(stop - v) };
    }
    return false;
}
