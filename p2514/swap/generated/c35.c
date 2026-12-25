/* Generated from c35.nl. Change that file, not this one.
 * newlangc 0.1.0 (P0 bootstrap), sources sha256:cd890b23cc2bae621e33685e69e72c13b61344258914416d76f04501a44dc4de
 * --emit-c-library --contracts=check */
#include "c35.h"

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
static _Bool nl_fn_11(const nl_read_span_type_6 nl_local_5, const uint8_t nl_local_6, const uint8_t nl_local_7, const uint8_t nl_local_8, const uint8_t nl_local_9, const uint8_t nl_local_10);
static _Bool nl_fn_10(const nl_read_span_type_6 nl_local_17, const uint8_t nl_local_18, const uint8_t nl_local_19, const uint8_t nl_local_20);
static uint8_t nl_fn_13(const nl_read_span_type_6 nl_local_4);
static uint8_t nl_fn_12(const nl_type_11 nl_local_2);

static _Bool nl_fn_11(const nl_read_span_type_6 nl_local_5, const uint8_t nl_local_6, const uint8_t nl_local_7, const uint8_t nl_local_8, const uint8_t nl_local_9, const uint8_t nl_local_10)
{
    (void)nl_local_5;
    (void)nl_local_6;
    (void)nl_local_7;
    (void)nl_local_8;
    (void)nl_local_9;
    (void)nl_local_10;
    const nl_read_span_type_6 nl_actual_3_0 = nl_local_5;
    const size_t nl_span_length_3 = nl_actual_3_0.length;
    const size_t nl_int_5_0 = nl_span_length_3;
    const size_t nl_int_5_1 = ((size_t)UINTMAX_C(5));
    const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 == (uintmax_t)nl_int_5_1);
    _Bool nl_if_value_1_6;
    if (nl_binary_5) {
        const nl_read_span_type_6 nl_actual_4_0 = nl_local_5;
        const size_t nl_actual_4_1 = ((size_t)UINTMAX_C(0));
        const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
        (void)nl_span_4;
        const uint8_t nl_read_5 = *nl_span_4;
        const uint8_t nl_int_7_0 = nl_read_5;
        const uint8_t nl_int_7_1 = nl_local_6;
        const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 == (uintmax_t)nl_int_7_1);
        _Bool nl_if_value_2_8;
        if (nl_binary_7) {
            const nl_read_span_type_6 nl_actual_4_0 = nl_local_5;
            const size_t nl_actual_4_1 = ((size_t)UINTMAX_C(1));
            const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
            (void)nl_span_4;
            const uint8_t nl_read_5 = *nl_span_4;
            const uint8_t nl_int_7_0 = nl_read_5;
            const uint8_t nl_int_7_1 = nl_local_7;
            const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 == (uintmax_t)nl_int_7_1);
            _Bool nl_if_value_3_8;
            if (nl_binary_7) {
                const nl_read_span_type_6 nl_actual_4_0 = nl_local_5;
                const size_t nl_actual_4_1 = ((size_t)UINTMAX_C(2));
                const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
                (void)nl_span_4;
                const uint8_t nl_read_5 = *nl_span_4;
                const uint8_t nl_int_7_0 = nl_read_5;
                const uint8_t nl_int_7_1 = nl_local_8;
                const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 == (uintmax_t)nl_int_7_1);
                _Bool nl_if_value_4_8;
                if (nl_binary_7) {
                    const nl_read_span_type_6 nl_actual_4_0 = nl_local_5;
                    const size_t nl_actual_4_1 = ((size_t)UINTMAX_C(3));
                    const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
                    (void)nl_span_4;
                    const uint8_t nl_read_5 = *nl_span_4;
                    const uint8_t nl_int_7_0 = nl_read_5;
                    const uint8_t nl_int_7_1 = nl_local_9;
                    const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 == (uintmax_t)nl_int_7_1);
                    _Bool nl_if_value_5_8;
                    if (nl_binary_7) {
                        const nl_read_span_type_6 nl_actual_4_0 = nl_local_5;
                        const size_t nl_actual_4_1 = ((size_t)UINTMAX_C(4));
                        const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
                        (void)nl_span_4;
                        const uint8_t nl_read_5 = *nl_span_4;
                        const uint8_t nl_int_7_0 = nl_read_5;
                        const uint8_t nl_int_7_1 = nl_local_10;
                        const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 == (uintmax_t)nl_int_7_1);
                        nl_if_value_5_8 = nl_binary_7;
                    } else {
                        nl_if_value_5_8 = ((_Bool)0);
                    }
                    nl_if_value_4_8 = nl_if_value_5_8;
                } else {
                    nl_if_value_4_8 = ((_Bool)0);
                }
                nl_if_value_3_8 = nl_if_value_4_8;
            } else {
                nl_if_value_3_8 = ((_Bool)0);
            }
            nl_if_value_2_8 = nl_if_value_3_8;
        } else {
            nl_if_value_2_8 = ((_Bool)0);
        }
        nl_if_value_1_6 = nl_if_value_2_8;
    } else {
        nl_if_value_1_6 = ((_Bool)0);
    }
    return nl_if_value_1_6;
}

static _Bool nl_fn_10(const nl_read_span_type_6 nl_local_17, const uint8_t nl_local_18, const uint8_t nl_local_19, const uint8_t nl_local_20)
{
    (void)nl_local_17;
    (void)nl_local_18;
    (void)nl_local_19;
    (void)nl_local_20;
    const nl_read_span_type_6 nl_actual_3_0 = nl_local_17;
    const size_t nl_span_length_3 = nl_actual_3_0.length;
    const size_t nl_int_5_0 = nl_span_length_3;
    const size_t nl_int_5_1 = ((size_t)UINTMAX_C(3));
    const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 == (uintmax_t)nl_int_5_1);
    _Bool nl_if_value_1_6;
    if (nl_binary_5) {
        const nl_read_span_type_6 nl_actual_4_0 = nl_local_17;
        const size_t nl_actual_4_1 = ((size_t)UINTMAX_C(0));
        const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
        (void)nl_span_4;
        const uint8_t nl_read_5 = *nl_span_4;
        const uint8_t nl_int_7_0 = nl_read_5;
        const uint8_t nl_int_7_1 = nl_local_18;
        const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 == (uintmax_t)nl_int_7_1);
        _Bool nl_if_value_2_8;
        if (nl_binary_7) {
            const nl_read_span_type_6 nl_actual_4_0 = nl_local_17;
            const size_t nl_actual_4_1 = ((size_t)UINTMAX_C(1));
            const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
            (void)nl_span_4;
            const uint8_t nl_read_5 = *nl_span_4;
            const uint8_t nl_int_7_0 = nl_read_5;
            const uint8_t nl_int_7_1 = nl_local_19;
            const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 == (uintmax_t)nl_int_7_1);
            _Bool nl_if_value_3_8;
            if (nl_binary_7) {
                const nl_read_span_type_6 nl_actual_4_0 = nl_local_17;
                const size_t nl_actual_4_1 = ((size_t)UINTMAX_C(2));
                const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
                (void)nl_span_4;
                const uint8_t nl_read_5 = *nl_span_4;
                const uint8_t nl_int_7_0 = nl_read_5;
                const uint8_t nl_int_7_1 = nl_local_20;
                const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 == (uintmax_t)nl_int_7_1);
                nl_if_value_3_8 = nl_binary_7;
            } else {
                nl_if_value_3_8 = ((_Bool)0);
            }
            nl_if_value_2_8 = nl_if_value_3_8;
        } else {
            nl_if_value_2_8 = ((_Bool)0);
        }
        nl_if_value_1_6 = nl_if_value_2_8;
    } else {
        nl_if_value_1_6 = ((_Bool)0);
    }
    return nl_if_value_1_6;
}

static uint8_t nl_fn_13(const nl_read_span_type_6 nl_local_4)
{
    (void)nl_local_4;
    const nl_read_span_type_6 nl_actual_2_0 = nl_local_4;
    const uint8_t nl_actual_2_1 = 110;
    const uint8_t nl_actual_2_2 = 101;
    const uint8_t nl_actual_2_3 = 118;
    const uint8_t nl_actual_2_4 = 101;
    const uint8_t nl_actual_2_5 = 114;
    const _Bool nl_call_2 = nl_fn_11(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2, nl_actual_2_3, nl_actual_2_4, nl_actual_2_5);
    if (nl_call_2) {
        return 1;
    } else {
    }
    const nl_read_span_type_6 nl_actual_13_0 = nl_local_4;
    const uint8_t nl_actual_13_1 = 102;
    const uint8_t nl_actual_13_2 = 97;
    const uint8_t nl_actual_13_3 = 108;
    const uint8_t nl_actual_13_4 = 115;
    const uint8_t nl_actual_13_5 = 101;
    const _Bool nl_call_13 = nl_fn_11(nl_actual_13_0, nl_actual_13_1, nl_actual_13_2, nl_actual_13_3, nl_actual_13_4, nl_actual_13_5);
    if (nl_call_13) {
        return 1;
    } else {
    }
    const nl_read_span_type_6 nl_actual_24_0 = nl_local_4;
    const uint8_t nl_actual_24_1 = 97;
    const uint8_t nl_actual_24_2 = 108;
    const uint8_t nl_actual_24_3 = 108;
    const _Bool nl_call_24 = nl_fn_10(nl_actual_24_0, nl_actual_24_1, nl_actual_24_2, nl_actual_24_3);
    if (nl_call_24) {
        return 2;
    } else {
    }
    const nl_read_span_type_6 nl_actual_33_0 = nl_local_4;
    const uint8_t nl_actual_33_1 = 110;
    const uint8_t nl_actual_33_2 = 111;
    const uint8_t nl_actual_33_3 = 119;
    const _Bool nl_call_33 = nl_fn_10(nl_actual_33_0, nl_actual_33_1, nl_actual_33_2, nl_actual_33_3);
    uint8_t nl_if_value_1_38;
    if (nl_call_33) {
        nl_if_value_1_38 = 2;
    } else {
        nl_if_value_1_38 = 0;
    }
    return nl_if_value_1_38;
}

static uint8_t nl_fn_12(const nl_type_11 nl_local_2)
{
    (void)nl_local_2;
    const nl_type_11 nl_matched_1_3 = nl_local_2;
    uint8_t nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 1: {
        nl_match_value_1_3 = 3;
        break;
    }
    case 2: {
        const nl_read_span_type_6 nl_local_3 = nl_matched_1_3.some;
        (void)nl_local_3;
        const nl_read_span_type_6 nl_actual_2_0 = nl_local_3;
        const uint8_t nl_call_2 = nl_fn_13(nl_actual_2_0);
        nl_match_value_1_3 = nl_call_2;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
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

uint8_t value_kind(const char *nl_a0)
{
    const size_t nl_n0 = nl_a0 ? nl_text_length(nl_a0) : 0;
    (void)nl_range_end("value_kind", "value", nl_a0, nl_n0, sizeof(uint8_t), _Alignof(uint8_t));
    nl_type_11 nl_o0 = {.tag = 1};
    if (nl_a0) {
        nl_o0.tag = 2;
        nl_o0.some = (nl_read_span_type_6){(const uint8_t *)nl_a0, nl_n0};
    }
    return nl_fn_12(nl_o0);
}
