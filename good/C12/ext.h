#ifndef EXT_H
#define EXT_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
void x_flip(bool *s, size_t n);
void x_mask(uint8_t *s, size_t n, uint8_t v);
uint32_t x_add(uint32_t *s, size_t n, uint32_t v);
#endif
