/* Generated from c187.nl. Change that file, not this one.
 * newlangc 0.1.0 (P0 bootstrap), sources sha256:cd890b23cc2bae621e33685e69e72c13b61344258914416d76f04501a44dc4de
 * --emit-c-library --contracts=check */
#include "c187.h"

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
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_6;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_6;
static uint8_t nl_fn_10(size_t *const nl_local_8, size_t *const nl_local_9, const nl_write_span_type_6 nl_local_10, const nl_read_span_type_6 nl_local_11, const size_t nl_local_12, const size_t nl_local_13, const _Bool nl_local_14);

static uint8_t nl_fn_10(size_t *const nl_local_8, size_t *const nl_local_9, const nl_write_span_type_6 nl_local_10, const nl_read_span_type_6 nl_local_11, const size_t nl_local_12, const size_t nl_local_13, const _Bool nl_local_14)
{
    (void)nl_local_8;
    (void)nl_local_9;
    (void)nl_local_10;
    (void)nl_local_11;
    (void)nl_local_12;
    (void)nl_local_13;
    (void)nl_local_14;
    const size_t nl_read_3 = *nl_local_9;
    const size_t nl_local_15 = nl_read_3;
    (void)nl_local_15;
    const _Bool nl_binary_8 = nl_local_15 > ((size_t)UINTMAX_C(9223372036854775807));
    if (nl_binary_8) {
        return 2;
    } else {
    }
    const _Bool nl_binary_15 = nl_local_12 > ((size_t)UINTMAX_C(2));
    if (nl_binary_15) {
        return 2;
    } else {
    }
    const size_t nl_int_22_0 = nl_local_15;
    const size_t nl_int_22_1 = nl_local_12;
    const size_t nl_binary_22 = (size_t)((uintmax_t)nl_int_22_0 + (uintmax_t)nl_int_22_1);
    const size_t nl_local_16 = nl_binary_22;
    (void)nl_local_16;
    const size_t nl_incoming_25 = nl_local_16;
    *nl_local_9 = nl_incoming_25;
    if (nl_local_14) {
        const _Bool nl_binary_4 = nl_local_16 >= nl_local_13;
        if (nl_binary_4) {
            return 1;
        } else {
        }
    } else {
    }
    const size_t nl_read_33 = *nl_local_8;
    const size_t nl_local_17 = nl_read_33;
    (void)nl_local_17;
    const size_t nl_int_39_0 = nl_local_17;
    const nl_write_span_type_6 nl_actual_38_0 = nl_local_10;
    const size_t nl_span_length_38 = nl_actual_38_0.length;
    const size_t nl_int_39_1 = nl_span_length_38;
    const _Bool nl_binary_39 = (_Bool)((uintmax_t)nl_int_39_0 > (uintmax_t)nl_int_39_1);
    if (nl_binary_39) {
        return 3;
    } else {
    }
    const nl_write_span_type_6 nl_actual_45_0 = nl_local_10;
    const size_t nl_span_length_45 = nl_actual_45_0.length;
    const size_t nl_int_47_0 = nl_span_length_45;
    const size_t nl_int_47_1 = nl_local_17;
    const size_t nl_binary_47 = (size_t)((uintmax_t)nl_int_47_0 - (uintmax_t)nl_int_47_1);
    const size_t nl_local_18 = nl_binary_47;
    (void)nl_local_18;
    const nl_read_span_type_6 nl_actual_51_0 = nl_local_11;
    const size_t nl_span_length_51 = nl_actual_51_0.length;
    const size_t nl_int_53_0 = nl_span_length_51;
    const size_t nl_int_53_1 = nl_local_18;
    const _Bool nl_binary_53 = (_Bool)((uintmax_t)nl_int_53_0 > (uintmax_t)nl_int_53_1);
    if (nl_binary_53) {
        return 3;
    } else {
    }
    const size_t nl_int_61_0 = nl_local_17;
    const nl_read_span_type_6 nl_actual_60_0 = nl_local_11;
    const size_t nl_span_length_60 = nl_actual_60_0.length;
    const size_t nl_int_61_1 = nl_span_length_60;
    const size_t nl_binary_61 = (size_t)((uintmax_t)nl_int_61_0 + (uintmax_t)nl_int_61_1);
    const size_t nl_local_19 = nl_binary_61;
    (void)nl_local_19;
    const nl_write_span_type_6 nl_actual_68_0 = nl_local_10;
    const size_t nl_actual_68_1 = nl_local_17;
    const nl_read_span_type_6 nl_actual_67_0 = nl_local_11;
    const size_t nl_span_length_67 = nl_actual_67_0.length;
    const size_t nl_actual_68_2 = nl_span_length_67;
    const nl_write_span_type_6 nl_span_68 = { nl_actual_68_2 ? nl_actual_68_0.data + nl_actual_68_1 : NULL, nl_actual_68_2 };
    (void)nl_span_68;
    const nl_write_span_type_6 nl_local_20 = nl_span_68;
    (void)nl_local_20;
    size_t nl_loop_carry_72 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_21 = nl_loop_carry_72;
        (void)nl_local_21;
        const size_t nl_int_5_0 = nl_local_21;
        const nl_read_span_type_6 nl_actual_4_0 = nl_local_11;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
        if (nl_binary_5) {
            const size_t nl_int_5_0 = nl_local_21;
            const nl_write_span_type_6 nl_actual_4_0 = nl_local_20;
            const size_t nl_span_length_4 = nl_actual_4_0.length;
            const size_t nl_int_5_1 = nl_span_length_4;
            const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
            if (nl_binary_5) {
                const nl_write_span_type_6 nl_actual_5_0 = nl_local_20;
                const size_t nl_actual_5_1 = nl_local_21;
                uint8_t *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
                (void)nl_span_5;
                const nl_read_span_type_6 nl_actual_8_0 = nl_local_11;
                const size_t nl_actual_8_1 = nl_local_21;
                const uint8_t *const nl_span_8 = nl_actual_8_0.data + nl_actual_8_1;
                (void)nl_span_8;
                const uint8_t nl_read_9 = *nl_span_8;
                const uint8_t nl_incoming_2 = nl_read_9;
                *nl_span_5 = nl_incoming_2;
                const size_t nl_int_13_0 = nl_local_21;
                const size_t nl_int_13_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_13 = (size_t)((uintmax_t)nl_int_13_0 + (uintmax_t)nl_int_13_1);
                const size_t nl_loop_next_14_0 = nl_binary_13;
                nl_loop_carry_72 = nl_loop_next_14_0;
                continue;
            } else {
                break;
            }
        } else {
            break;
        }
    }
    const size_t nl_incoming_74 = nl_local_19;
    *nl_local_8 = nl_incoming_74;
    return 0;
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

uint8_t blank(size_t *nl_a0, size_t *nl_a1, uint8_t *nl_a2, size_t nl_n2, const uint8_t *nl_a3, size_t nl_n3, size_t nl_a4, size_t nl_a5, bool nl_a6)
{
    if (!nl_a0)
        nl_refuse("blank", "filled", "1: the pointer is NULL");
    if (!nl_a1)
        nl_refuse("blank", "reached", "1: the pointer is NULL");
    if (!nl_a2)
        nl_refuse("blank", "buf", "1: the pointer is NULL");
    if (!nl_a3)
        nl_refuse("blank", "ch", "1: the pointer is NULL");
    const uintptr_t nl_e0 = nl_range_end("blank", "filled", nl_a0, 1, sizeof(size_t), _Alignof(size_t));
    const uintptr_t nl_e1 = nl_range_end("blank", "reached", nl_a1, 1, sizeof(size_t), _Alignof(size_t));
    const uintptr_t nl_e2 = nl_range_end("blank", "buf", nl_a2, nl_n2, sizeof(uint8_t), _Alignof(uint8_t));
    const uintptr_t nl_e3 = nl_range_end("blank", "ch", nl_a3, nl_n3, sizeof(uint8_t), _Alignof(uint8_t));
    nl_apart("blank", "filled and reached", nl_a0, nl_e0, nl_a1, nl_e1);
    nl_apart("blank", "filled and buf", nl_a0, nl_e0, nl_a2, nl_e2);
    nl_apart("blank", "filled and ch", nl_a0, nl_e0, nl_a3, nl_e3);
    nl_apart("blank", "reached and buf", nl_a1, nl_e1, nl_a2, nl_e2);
    nl_apart("blank", "reached and ch", nl_a1, nl_e1, nl_a3, nl_e3);
    return nl_fn_10(nl_a0, nl_a1, (nl_write_span_type_6){nl_a2, nl_n2}, (nl_read_span_type_6){nl_a3, nl_n3}, nl_a4, nl_a5, nl_a6);
}
