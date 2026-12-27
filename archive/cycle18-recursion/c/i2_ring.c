#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct ring { uint8_t data[1024]; size_t head, count; };
size_t ring_put(struct ring *r, const uint8_t *in, size_t n) { size_t i = 0; while (i < n && r->count < sizeof r->data) { r->data[(r->head + r->count) % sizeof r->data] = in[i++]; r->count++; } return i; }
size_t ring_take(struct ring *r, uint8_t *out, size_t n) { size_t i = 0; while (i < n && r->count > 0) { out[i++] = r->data[r->head]; r->head = (r->head + 1) % sizeof r->data; r->count--; } return i; }
