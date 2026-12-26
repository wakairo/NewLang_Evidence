#ifndef EXT_H
#define EXT_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
size_t x_join(uint8_t *d, size_t dn, const uint8_t *a, size_t an, const uint8_t *b, size_t bn);
uint32_t x_sum(const uint8_t *s, size_t n);
#endif
