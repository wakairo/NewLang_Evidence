#ifndef SINK_H
#define SINK_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
struct sink { size_t limit, count, position[8]; int32_t value[8]; size_t notes, note_size; };
bool sink_put(struct sink *s, size_t position, int32_t value);
void sink_note(struct sink *s, const uint8_t *text, size_t size);
#endif
