/* The acts on memory that Pank has no form for. */
#ifndef MEM_H
#define MEM_H
#include <stddef.h>
#include <stdint.h>
static inline uint8_t rd8(size_t a) { return *(const uint8_t *)a; }
static inline uint32_t rd32(size_t a) { return *(const uint32_t *)a; }
static inline void wr32(size_t a, uint32_t v) { *(uint32_t *)a = v; }
static inline int32_t rds32(size_t a) { return *(const int32_t *)a; }
static inline void wrs32(size_t a, int32_t v) { *(int32_t *)a = v; }
#endif
