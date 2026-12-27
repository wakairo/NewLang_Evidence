#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct huff { long weight; int left, right; };          /* left is -1 for a letter */
struct code { uint32_t bits; int length; };
static void assign(const struct huff *nodes, int at, uint32_t bits, int length, struct code *codes) {
    if (nodes[at].left < 0) { codes[at].bits = bits; codes[at].length = length ? length : 1; return; }
    assign(nodes, nodes[at].left, bits << 1, length + 1, codes);
    assign(nodes, nodes[at].right, bits << 1 | 1, length + 1, codes);
}
void make_codes(const uint8_t *text, size_t n, struct code codes[256]) {
    struct huff nodes[511]; bool used[511] = { false }; int count = 256;
    for (int i = 0; i < 256; i++) nodes[i] = (struct huff){ 0, -1, -1 };
    memset(codes, 0, 256 * sizeof *codes);
    for (size_t i = 0; i < n; i++) nodes[text[i]].weight++;
    for (;;) {
        int a = -1, b = -1;
        for (int i = 0; i < count; i++) {
            if (used[i] || nodes[i].weight == 0) continue;
            if (a < 0 || nodes[i].weight < nodes[a].weight) { b = a; a = i; } else if (b < 0 || nodes[i].weight < nodes[b].weight) b = i;
        }
        if (a < 0) return;
        if (b < 0) { assign(nodes, a, 0, 0, codes); return; }
        used[a] = used[b] = true;
        nodes[count++] = (struct huff){ nodes[a].weight + nodes[b].weight, a, b };
    }
}
size_t encode(const uint8_t *text, size_t n, const struct code *codes, uint8_t *out) {
    size_t bit = 0;
    for (size_t i = 0; i < n; i++) for (int k = codes[text[i]].length - 1; k >= 0; k--, bit++) {
        if (bit % 8 == 0) out[bit / 8] = 0;
        if (codes[text[i]].bits >> k & 1) out[bit / 8] |= (uint8_t)(128 >> bit % 8);
    }
    return bit;
}
