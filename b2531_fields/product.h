/* The product: the only place that knows the layout. */
#ifndef PRODUCT_H
#define PRODUCT_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
typedef struct counter {
    struct counter *next;
    size_t total, room;
    uint32_t key, seen;
    int fd;
    bool closed;
} counter;
/* made from a list of fields: one value read or written, nothing else */
static inline size_t   counter_total(const counter *s) { return s->total; }
static inline size_t   counter_room(const counter *s) { return s->room; }
static inline uint32_t counter_key(const counter *s) { return s->key; }
static inline bool     counter_closed(const counter *s) { return s->closed; }
static inline void counter_set_total(counter *s, size_t v) { s->total = v; }
static inline void counter_set_room(counter *s, size_t v) { s->room = v; }
#endif
