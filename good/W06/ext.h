#ifndef EXT_H
#define EXT_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
struct src { const uint8_t *p; size_t n; size_t at; };
size_t src_read(struct src *s, uint8_t *to, size_t n);
#endif
