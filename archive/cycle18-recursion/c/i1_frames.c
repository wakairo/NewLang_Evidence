#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct framer { uint8_t body[256]; int have, need; };      /* need is -1 before the length */
void framer_begin(struct framer *f) { f->have = 0; f->need = -1; }
bool framer_byte(struct framer *f, uint8_t b) {              /* true when a frame is complete */
    if (f->need < 0) { f->need = b; f->have = 0; } else f->body[f->have++] = b;
    if (f->have < f->need) return false;
    f->need = -1;
    return true;
}
int framer_feed(struct framer *f, const uint8_t *in, size_t n, void (*done)(const uint8_t *, int)) {
    int frames = 0;
    for (size_t i = 0; i < n; i++) if (framer_byte(f, in[i])) { done(f->body, f->have); frames++; }
    return frames;
}
