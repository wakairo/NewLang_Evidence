#ifndef EXT_H
#define EXT_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
typedef struct { int busy; int dead; size_t n; uint8_t last[8]; } port_t;
int32_t port_write(port_t *p, const uint8_t *s, size_t n);
#endif
