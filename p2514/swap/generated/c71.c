/* Generated from c71.nl. Change that file, not this one.
 * newlangc 0.1.0 (P0 bootstrap), sources sha256:cd890b23cc2bae621e33685e69e72c13b61344258914416d76f04501a44dc4de
 * --emit-c-library --contracts=check */
#include "c71.h"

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
static size_t nl_fn_10(size_t *const nl_local_5, const size_t nl_local_6, const uint8_t nl_local_7, const size_t nl_local_8);

static size_t nl_fn_10(size_t *const nl_local_5, const size_t nl_local_6, const uint8_t nl_local_7, const size_t nl_local_8)
{
    (void)nl_local_5;
    (void)nl_local_6;
    (void)nl_local_7;
    (void)nl_local_8;
    const _Bool nl_binary_4 = nl_local_6 > ((size_t)UINTMAX_C(9223372036854775807));
    if (nl_binary_4) {
        return nl_local_6;
    } else {
    }
    const _Bool nl_binary_11 = nl_local_8 > ((size_t)UINTMAX_C(2));
    if (nl_binary_11) {
        return nl_local_6;
    } else {
    }
    const uint8_t nl_int_18_0 = nl_local_7;
    const uint8_t nl_int_18_1 = 8;
    const _Bool nl_binary_18 = (_Bool)((uintmax_t)nl_int_18_0 == (uintmax_t)nl_int_18_1);
    if (nl_binary_18) {
        const size_t nl_read_3 = *nl_local_5;
        const size_t nl_local_9 = nl_read_3;
        (void)nl_local_9;
        const _Bool nl_binary_8 = nl_local_9 < nl_local_6;
        size_t nl_if_value_2_9;
        if (nl_binary_8) {
            const size_t nl_int_4_0 = nl_local_6;
            const size_t nl_int_4_1 = nl_local_9;
            const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 - (uintmax_t)nl_int_4_1);
            nl_if_value_2_9 = nl_binary_4;
        } else {
            nl_if_value_2_9 = ((size_t)UINTMAX_C(0));
        }
        return nl_if_value_2_9;
    } else {
    }
    const uint8_t nl_int_25_0 = nl_local_7;
    const uint8_t nl_int_25_1 = 13;
    const _Bool nl_binary_25 = (_Bool)((uintmax_t)nl_int_25_0 == (uintmax_t)nl_int_25_1);
    if (nl_binary_25) {
        return ((size_t)UINTMAX_C(0));
    } else {
    }
    const uint8_t nl_int_32_0 = nl_local_7;
    const uint8_t nl_int_32_1 = 9;
    const _Bool nl_binary_32 = (_Bool)((uintmax_t)nl_int_32_0 == (uintmax_t)nl_int_32_1);
    if (nl_binary_32) {
        const size_t nl_incoming_2 = ((size_t)UINTMAX_C(1));
        *nl_local_5 = nl_incoming_2;
        const size_t nl_binary_8 = nl_local_6 % ((size_t)UINTMAX_C(8));
        const size_t nl_local_9 = nl_binary_8;
        (void)nl_local_9;
        const size_t nl_int_13_0 = ((size_t)UINTMAX_C(8));
        const size_t nl_int_13_1 = nl_local_9;
        const size_t nl_binary_13 = (size_t)((uintmax_t)nl_int_13_0 - (uintmax_t)nl_int_13_1);
        const size_t nl_local_10 = nl_binary_13;
        (void)nl_local_10;
        const size_t nl_int_18_0 = nl_local_6;
        const size_t nl_int_18_1 = nl_local_10;
        const size_t nl_binary_18 = (size_t)((uintmax_t)nl_int_18_0 + (uintmax_t)nl_int_18_1);
        return nl_binary_18;
    } else {
    }
    const size_t nl_incoming_37 = nl_local_8;
    *nl_local_5 = nl_incoming_37;
    const size_t nl_int_43_0 = nl_local_6;
    const size_t nl_int_43_1 = nl_local_8;
    const size_t nl_binary_43 = (size_t)((uintmax_t)nl_int_43_0 + (uintmax_t)nl_int_43_1);
    return nl_binary_43;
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

size_t adjust_column_core(size_t *nl_a0, size_t nl_a1, uint8_t nl_a2, size_t nl_a3)
{
    if (!nl_a0)
        nl_refuse("adjust_column_core", "last_width", "1: the pointer is NULL");
    (void)nl_range_end("adjust_column_core", "last_width", nl_a0, 1, sizeof(size_t), _Alignof(size_t));
    return nl_fn_10(nl_a0, nl_a1, nl_a2, nl_a3);
}
