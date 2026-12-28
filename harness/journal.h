#ifndef JOURNAL_H
#define JOURNAL_H
#include <stddef.h>
#include <stdint.h>
struct journal;
int32_t journal_add(struct journal *j, uint32_t code, const uint8_t *text, size_t size);
uint32_t journal_count(const struct journal *j);
#endif
