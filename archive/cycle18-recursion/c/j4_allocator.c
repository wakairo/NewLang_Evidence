#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct block { size_t size; bool free; struct block *next; };
static _Alignas(max_align_t) uint8_t area[65536];
static struct block *blocks;
void *take(size_t size) {
    if (!blocks) { blocks = (struct block *)area; *blocks = (struct block){ sizeof area - sizeof(struct block), true, NULL }; }
    if (size > sizeof area) return NULL;
    size = (size + 15) / 16 * 16;
    for (struct block *b = blocks; b; b = b->next) {
        if (!b->free || b->size < size) continue;
        if (b->size >= size + sizeof(struct block) + 16) {
            struct block *rest = (struct block *)((uint8_t *)(b + 1) + size);
            *rest = (struct block){ b->size - size - sizeof(struct block), true, b->next };
            b->size = size; b->next = rest;
        }
        b->free = false;
        return b + 1;
    }
    return NULL;
}
void give(void *p) {
    if (!p) return;
    ((struct block *)p - 1)->free = true;
    for (struct block *b = blocks; b; b = b->next) while (b->free && b->next && b->next->free) { b->size += sizeof(struct block) + b->next->size; b->next = b->next->next; }
}
