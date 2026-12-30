#ifndef REBOX_API_H
#define REBOX_API_H
#include <stddef.h>
#include <stdint.h>

/* The three ranges are live, initialized, non-null and disjoint. */
int32_t rebox(const uint8_t *in, size_t n, uint8_t *out, size_t cap, size_t *used);
#endif
