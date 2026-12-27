/* Generated from l.nl. Change that file, not this one.
 * newlangc 0.1.0 (P0 bootstrap), sources sha256:39bc640539f7bfb450c4691e335833a00da0634efc72413cc2112f58c5d0bd0f
 * --emit-c-library --contracts=check */
#include "note.h"
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

/* The C compiler compares each call with the declaration of C. */
#pragma GCC diagnostic error "-Wconversion"
#pragma GCC diagnostic error "-Wsign-conversion"
#pragma GCC diagnostic error "-Wint-conversion"
#pragma GCC diagnostic error "-Wincompatible-pointer-types"
#pragma GCC diagnostic error "-Wimplicit-function-declaration"
#ifdef __clang__
#pragma GCC diagnostic error "-Wincompatible-pointer-types-discards-qualifiers"
#else
#pragma GCC diagnostic error "-Wdiscarded-qualifiers"
#endif
#pragma GCC diagnostic ignored "-Wpointer-sign"
struct nl_none;
uint32_t nl_extern_lib_note(uint32_t nl_a0);

uint32_t nl_extern_lib_note(uint32_t nl_a0)
{
#ifndef note
    _Static_assert(!(__builtin_types_compatible_p(__typeof__(note), __typeof__(note(nl_a0))(void)) &&
                     __builtin_types_compatible_p(__typeof__(note), __typeof__(note(nl_a0))(struct nl_none *))),
                   "the C declaration of note does not name its parameters");
#endif
    return note(nl_a0);
}
