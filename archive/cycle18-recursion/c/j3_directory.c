#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct entry { const char *name; uint64_t size; struct entry *children, *next; };
uint64_t directory_size(const struct entry *e) {
    uint64_t sum = e->size;
    for (const struct entry *c = e->children; c; c = c->next) sum += directory_size(c);
    return sum;
}
