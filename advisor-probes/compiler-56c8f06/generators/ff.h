#pragma once
#include <stddef.h>
#include <stdint.h>
typedef struct Log { uint8_t *d; size_t n, cap; } Log;
int64_t c_read(int32_t fd, uint8_t *to, size_t n);
int64_t c_write(int32_t fd, const uint8_t *from, size_t n);
int32_t log_put(Log *l, const uint8_t *t, size_t n);
size_t pick(size_t n);
void mix(uint8_t *a, size_t an, const uint8_t *b, size_t bn);
