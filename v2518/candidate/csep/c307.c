#include <config.h>
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include "c307.h"
bool past_root(const int16_t *primes, size_t i, uint64_t t0)
{ if (668 <= i + 8) return true; int_least32_t p = primes[i + 8]; return p * p > t0; }
