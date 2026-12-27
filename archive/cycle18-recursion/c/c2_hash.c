#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct item { char *key; int value; struct item *next; };
struct table { struct item *buckets[256]; };
static unsigned hash(const char *s) { unsigned h = 2166136261u; while (*s) h = (h ^ (unsigned char)*s++) * 16777619u; return h % 256; }
bool put(struct table *t, const char *key, int value) {
    unsigned h = hash(key);
    for (struct item *i = t->buckets[h]; i; i = i->next) if (!strcmp(i->key, key)) { i->value = value; return true; }
    struct item *i = malloc(sizeof *i);
    if (!i) return false;
    i->key = strdup(key);
    if (!i->key) { free(i); return false; }
    i->value = value; i->next = t->buckets[h]; t->buckets[h] = i;
    return true;
}
bool get(const struct table *t, const char *key, int *value) {
    for (struct item *i = t->buckets[hash(key)]; i; i = i->next) if (!strcmp(i->key, key)) { *value = i->value; return true; }
    return false;
}
bool erase(struct table *t, const char *key) {
    for (struct item **i = &t->buckets[hash(key)]; *i; i = &(*i)->next)
        if (!strcmp((*i)->key, key)) { struct item *dead = *i; *i = dead->next; free(dead->key); free(dead); return true; }
    return false;
}
