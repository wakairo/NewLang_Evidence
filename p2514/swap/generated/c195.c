/* Generated from c195.nl. Change that file, not this one.
 * newlangc 0.1.0 (P0 bootstrap), sources sha256:cd890b23cc2bae621e33685e69e72c13b61344258914416d76f04501a44dc4de
 * --emit-c-library --contracts=check */
#include "c195.h"

#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_6;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_6;
typedef struct { uint8_t tag; union { nl_read_span_type_6 some; }; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 24 && _Alignof(nl_type_11) == 8 && offsetof(nl_type_11, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_11, some) == 8 && sizeof(nl_read_span_type_6) == 16 && _Alignof(nl_read_span_type_6) == 8, "NewLang payload target layout");
static size_t nl_fn_11(const nl_read_span_type_6 nl_local_4);
static _Bool nl_fn_10(const nl_type_11 nl_local_2);

static size_t nl_fn_11(const nl_read_span_type_6 nl_local_4)
{
    (void)nl_local_4;
    const nl_read_span_type_6 nl_actual_3_0 = nl_local_4;
    const size_t nl_span_length_3 = nl_actual_3_0.length;
    return nl_span_length_3;
}

static _Bool nl_fn_10(const nl_type_11 nl_local_2)
{
    (void)nl_local_2;
    const nl_type_11 nl_matched_1_3 = nl_local_2;
    switch (nl_matched_1_3.tag) {
    case 1: {
        return ((_Bool)0);
    }
    case 2: {
        const nl_read_span_type_6 nl_local_3 = nl_matched_1_3.some;
        (void)nl_local_3;
        const nl_read_span_type_6 nl_actual_2_0 = nl_local_3;
        const size_t nl_call_2 = nl_fn_11(nl_actual_2_0);
        (void)nl_call_2;
        break;
    }
    default: abort();
    }
    return ((_Bool)1);
}

#include <stdio.h>
#include <stdlib.h>

static _Noreturn void nl_refuse(const char *function, const char *argument,
                                const char *reason)
{
    fprintf(stderr, "NewLang: %s: %s: %s\n", function, argument, reason);
    abort();
}
static inline uintptr_t nl_range_end(const char *function, const char *argument,
                                     const void *start, size_t count, size_t size,
                                     size_t alignment)
{
    const uintptr_t first = (uintptr_t)start;
    if (count > PTRDIFF_MAX / size)
        nl_refuse(function, argument, "2: the range is larger than PTRDIFF_MAX bytes");
    if (count * size > UINTPTR_MAX - first)
        nl_refuse(function, argument, "3: the range passes the last address");
    if (count && first % alignment)
        nl_refuse(function, argument, "5: the address does not suit the type");
    return first + count * size;
}
static inline size_t nl_text_length(const char *text)
{
    size_t length = 0;
    while (text[length])
        ++length;
    return length;
}

bool reply(const char *nl_a0)
{
    const size_t nl_n0 = nl_a0 ? nl_text_length(nl_a0) : 0;
    (void)nl_range_end("reply", "gitdir", nl_a0, nl_n0, sizeof(uint8_t), _Alignof(uint8_t));
    nl_type_11 nl_o0 = {.tag = 1};
    if (nl_a0) {
        nl_o0.tag = 2;
        nl_o0.some = (nl_read_span_type_6){(const uint8_t *)nl_a0, nl_n0};
    }
    return nl_fn_10(nl_o0);
}
