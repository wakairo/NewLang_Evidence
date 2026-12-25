/* Generated from c163.nl. Change that file, not this one.
 * newlangc 0.1.0 (P0 bootstrap), sources sha256:cd890b23cc2bae621e33685e69e72c13b61344258914416d76f04501a44dc4de
 * --emit-c-library --contracts=check */
#include "c163.h"

#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { _Bool elements[256]; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 256 && _Alignof(nl_type_11) == 1, "NewLang Array target layout");
typedef struct { const _Bool *data; size_t length; } nl_read_span_type_9;
typedef struct { _Bool *data; size_t length; } nl_write_span_type_9;
static _Bool nl_fn_10(const nl_type_11 *const nl_local_7, const nl_type_11 *const nl_local_8, const uint32_t nl_local_9, const _Bool nl_local_10, _Bool *const nl_local_11, _Bool *const nl_local_12);

static _Bool nl_fn_10(const nl_type_11 *const nl_local_7, const nl_type_11 *const nl_local_8, const uint32_t nl_local_9, const _Bool nl_local_10, _Bool *const nl_local_11, _Bool *const nl_local_12)
{
    (void)nl_local_7;
    (void)nl_local_8;
    (void)nl_local_9;
    (void)nl_local_10;
    (void)nl_local_11;
    (void)nl_local_12;
    _Bool nl_if_value_1_3;
    if (nl_local_10) {
        const uint32_t nl_int_4_0 = nl_local_9;
        const uint32_t nl_int_4_1 = ((uint32_t)UINTMAX_C(255));
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 <= (uintmax_t)nl_int_4_1);
        _Bool nl_if_value_2_5;
        if (nl_binary_4) {
            const size_t nl_local_13 = (size_t)nl_local_9;
            (void)nl_local_13;
            const nl_type_11 *const nl_actual_9_0 = nl_local_7;
            const nl_read_span_type_9 nl_span_9 = { nl_actual_9_0->elements, 256 };
            (void)nl_span_9;
            const nl_read_span_type_9 nl_actual_11_0 = nl_span_9;
            const size_t nl_actual_11_1 = nl_local_13;
            const _Bool *const nl_span_11 = nl_actual_11_0.data + nl_actual_11_1;
            (void)nl_span_11;
            const _Bool nl_read_12 = *nl_span_11;
            const _Bool nl_incoming_6 = nl_read_12;
            *nl_local_11 = nl_incoming_6;
            const nl_type_11 *const nl_actual_15_0 = nl_local_8;
            const nl_read_span_type_9 nl_span_15 = { nl_actual_15_0->elements, 256 };
            (void)nl_span_15;
            const nl_read_span_type_9 nl_actual_17_0 = nl_span_15;
            const size_t nl_actual_17_1 = nl_local_13;
            const _Bool *const nl_span_17 = nl_actual_17_0.data + nl_actual_17_1;
            (void)nl_span_17;
            const _Bool nl_read_18 = *nl_span_17;
            const _Bool nl_local_14 = nl_read_18;
            (void)nl_local_14;
            _Bool nl_if_value_3_24;
            if (nl_local_14) {
                nl_if_value_3_24 = ((_Bool)0);
            } else {
                nl_if_value_3_24 = ((_Bool)1);
            }
            const _Bool nl_incoming_21 = nl_if_value_3_24;
            *nl_local_12 = nl_incoming_21;
            nl_if_value_2_5 = ((_Bool)1);
        } else {
            nl_if_value_2_5 = ((_Bool)0);
        }
        nl_if_value_1_3 = nl_if_value_2_5;
    } else {
        nl_if_value_1_3 = ((_Bool)0);
    }
    return nl_if_value_1_3;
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
static inline void nl_apart(const char *function, const char *arguments,
                            const void *a, uintptr_t a_end, const void *b,
                            uintptr_t b_end)
{
    const uintptr_t a_start = (uintptr_t)a, b_start = (uintptr_t)b;
    if (a_start < b_end && b_start < a_end && a_start < a_end && b_start < b_end)
        nl_refuse(function, arguments, "4: the ranges overlap");
}

bool byte_class(const bool *nl_a0, const bool *nl_a1, uint32_t nl_a2, bool nl_a3, bool *nl_a4, bool *nl_a5)
{
    if (!nl_a0)
        nl_refuse("byte_class", "isprint", "1: the pointer is NULL");
    if (!nl_a1)
        nl_refuse("byte_class", "isspace", "1: the pointer is NULL");
    if (!nl_a4)
        nl_refuse("byte_class", "prints", "1: the pointer is NULL");
    if (!nl_a5)
        nl_refuse("byte_class", "in_word", "1: the pointer is NULL");
    const uintptr_t nl_e0 = nl_range_end("byte_class", "isprint", nl_a0, 256, sizeof(bool), _Alignof(bool));
    const uintptr_t nl_e1 = nl_range_end("byte_class", "isspace", nl_a1, 256, sizeof(bool), _Alignof(bool));
    const uintptr_t nl_e4 = nl_range_end("byte_class", "prints", nl_a4, 1, sizeof(bool), _Alignof(bool));
    const uintptr_t nl_e5 = nl_range_end("byte_class", "in_word", nl_a5, 1, sizeof(bool), _Alignof(bool));
    nl_apart("byte_class", "isprint and prints", nl_a0, nl_e0, nl_a4, nl_e4);
    nl_apart("byte_class", "isprint and in_word", nl_a0, nl_e0, nl_a5, nl_e5);
    nl_apart("byte_class", "isspace and prints", nl_a1, nl_e1, nl_a4, nl_e4);
    nl_apart("byte_class", "isspace and in_word", nl_a1, nl_e1, nl_a5, nl_e5);
    nl_apart("byte_class", "prints and in_word", nl_a4, nl_e4, nl_a5, nl_e5);
    return nl_fn_10((const nl_type_11 *)nl_a0, (const nl_type_11 *)nl_a1, nl_a2, nl_a3, nl_a4, nl_a5);
}
