#ifndef EXT_H
#define EXT_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
struct x_box { int32_t v; int32_t calls; };
typedef struct x_box x_box_t;
int32_t x_box_add(struct x_box *b, int32_t v);
int32_t x_box_get(const struct x_box *b);
void store(struct x_box *b, int32_t v);
int32_t x_same(const struct x_box *a, const struct x_box *b);
int32_t x_into(struct x_box *a, const struct x_box *b);
#endif
