#ifndef HANDLE_H
#define HANDLE_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
typedef struct handle_s {
    uint32_t total;
    uint32_t calls;
    const uint8_t *src;
    size_t left;
} Handle;
typedef struct {
    const uint8_t *at;
    size_t left;
} Source;
struct sink_s {
    size_t count;
    size_t sum;
};
uint32_t handle_add(Handle *h, uint8_t v);
size_t handle_store(struct handle_s *h, const uint8_t *s, size_t n);
uint32_t handle_total(const struct handle_s *h);
size_t handle_fill(Handle *h, uint8_t *to, size_t n);
bool source_next(Source *s, uint8_t *out);
bool sink_put(struct sink_s *k, uint8_t v);
#endif
