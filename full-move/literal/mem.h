/* The acts on memory that Pank has no form for. No library needs more. */
#ifndef MEM_H
#define MEM_H
#include <stddef.h>
#include <stdint.h>
#include <string.h>
static inline uint8_t rd8(size_t a) { return *(const uint8_t *)a; }
static inline void wr8(size_t a, uint8_t v) { *(uint8_t *)a = v; }
static inline uint32_t rd32(size_t a) { uint32_t v; memcpy(&v, (const void *)a, 4); return v; }
static inline void wr32(size_t a, uint32_t v) { memcpy((void *)a, &v, 4); }
#endif
