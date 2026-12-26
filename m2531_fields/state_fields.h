#pragma once
/* Made by fields.py; edit the list instead. */
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#include "prod.h"
#pragma GCC diagnostic push
#pragma GCC diagnostic error "-Wconversion"
#pragma GCC diagnostic error "-Wsign-conversion"
#pragma GCC diagnostic error "-Wfloat-conversion"
#pragma GCC diagnostic error "-Wint-conversion"
#pragma GCC diagnostic error "-Wincompatible-pointer-types"
static inline int32_t state_fd(const state *s)
{
	return s->fd;
}
static inline uint32_t state_x_have(const state *s)
{
	return s->x.have;
}
static inline void set_state_x_have(state *s, uint32_t v)
{
	_Static_assert(sizeof s->x.have, "");
	s->x.have = v;
}
static inline void state_window(const state *s, uint8_t *to)
{
	_Static_assert(sizeof s->window == 16 * sizeof(s->window[0]) && sizeof(s->window[0]) == sizeof(uint8_t)
		&& __builtin_types_compatible_p(__typeof__(s->window), __typeof__(s->window[0])[16]), "window: not Array<u8,16>");
	if (0) { uint8_t v = s->window[0]; (void)v; }
	memcpy(to, s->window, sizeof s->window);
}
static inline bool state_bb(const state *s)
{
	_Static_assert(_Generic(s->bb, bool: 1, default: 0), "bb: not bool");
	return s->bb;
}
static inline void set_state_bb(state *s, bool v)
{
	_Static_assert(_Generic(s->bb, bool: 1, default: 0), "bb: not bool");
	s->bb = v;
}
#pragma GCC diagnostic pop
