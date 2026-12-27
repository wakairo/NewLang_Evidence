/* Cursor B: head, end and place in one struct of C. Pank sees no field of it. What is
 * promised by hand: at <= end, and that the input lives as long as the cursor. */
#ifndef CURSOR_H
#define CURSOR_H
#include <stddef.h>
#include <stdint.h>
struct cursor { const uint8_t *head, *at, *end; };
static inline struct cursor cursor_of(const uint8_t *b, size_t n) { return (struct cursor){b, b, b + n}; }
static inline int32_t cursor_peek(const struct cursor *c) { return c->at < c->end ? *c->at : -1; }
static inline void cursor_step(struct cursor *c) { c->at += c->at < c->end; }
#endif
