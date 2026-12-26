#ifndef EXT_H
#define EXT_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
int32_t x_fill(uint8_t *s, size_t n, uint8_t k);
uint32_t x_sum(const uint8_t *s, size_t n);
#endif
