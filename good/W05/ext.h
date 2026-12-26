#ifndef EXT_H
#define EXT_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
struct sink { size_t cap; size_t n; uint8_t b[8]; };
size_t sink_write(struct sink *s, const uint8_t *p, size_t n);
#endif
