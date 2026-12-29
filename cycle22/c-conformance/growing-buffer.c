/* Generated from growing-buffer.nl. Change that file, not this one.
 * newlangc 0.1.0 (P0 bootstrap), sources sha256:c1363efc3661bcae07b01f828e5858430fe5afd70a9d219b9a8ce7871fa788a3
 * --emit-c-library --contracts=check */
#include "growing-buffer.h"

#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
_Static_assert(PTRDIFF_MAX == INTMAX_C(9223372036854775807), "NewLang range size mismatch");
typedef struct { void *data; size_t length; } nl_heap_array;
static void *(*volatile nl_allocate_zeroed)(size_t, size_t) = calloc;
static inline _Bool nl_try_heap_array(nl_heap_array *array, size_t length, size_t size)
{
    array->data = NULL;
    array->length = length;
    if (length - 1 < PTRDIFF_MAX / size)
        array->data = nl_allocate_zeroed(length, size);
    return !length || array->data;
}
static void (*volatile nl_release_zeroed)(void *) = free;
static inline void nl_release_heap(nl_heap_array array)
{
    if (array.length)
        nl_release_zeroed(array.data);
}
typedef struct { nl_heap_array f0; size_t f1; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 24 && _Alignof(nl_type_12) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 16, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_heap_array some; }; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 24 && _Alignof(nl_type_11) == 8 && offsetof(nl_type_11, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_11, some) == 8 && sizeof(nl_heap_array) == 16 && _Alignof(nl_heap_array) == 8, "NewLang payload target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_6;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_6;
static _Bool nl_fn_15(nl_type_12 *const nl_local_9, const uint8_t nl_local_10);
static _Bool nl_fn_13(nl_type_12 *const nl_local_13, const size_t nl_local_14);
static _Bool nl_fn_10(nl_type_12 *const nl_local_7, const uint8_t nl_local_8);
static size_t nl_fn_12(nl_type_12 *const nl_local_4);
static uint8_t nl_fn_14(const nl_type_12 *const nl_local_7, const size_t nl_local_8);
static uint8_t nl_fn_11(void);

static _Bool nl_fn_15(nl_type_12 *const nl_local_9, const uint8_t nl_local_10)
{
    (void)nl_local_9;
    (void)nl_local_10;
    nl_heap_array *const nl_field_ref_3 = &(nl_local_9->f0);
    nl_heap_array *const nl_actual_4_0 = nl_field_ref_3;
    const nl_write_span_type_6 nl_span_4 = { (uint8_t *)nl_actual_4_0->data, nl_actual_4_0->length };
    (void)nl_span_4;
    const nl_write_span_type_6 nl_local_11 = nl_span_4;
    (void)nl_local_11;
    size_t *const nl_field_ref_8 = &(nl_local_9->f1);
    const size_t nl_read_9 = *nl_field_ref_8;
    const size_t nl_local_12 = nl_read_9;
    (void)nl_local_12;
    const size_t nl_int_15_0 = nl_local_12;
    const nl_write_span_type_6 nl_actual_14_0 = nl_local_11;
    const size_t nl_span_length_14 = nl_actual_14_0.length;
    const size_t nl_int_15_1 = nl_span_length_14;
    const _Bool nl_binary_15 = (_Bool)((uintmax_t)nl_int_15_0 < (uintmax_t)nl_int_15_1);
    _Bool nl_if_value_1_16;
    if (nl_binary_15) {
        const nl_write_span_type_6 nl_actual_5_0 = nl_local_11;
        const size_t nl_actual_5_1 = nl_local_12;
        uint8_t *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
        (void)nl_span_5;
        const uint8_t nl_incoming_2 = nl_local_10;
        *nl_span_5 = nl_incoming_2;
        size_t *const nl_field_ref_10 = &(nl_local_9->f1);
        const size_t nl_int_13_0 = nl_local_12;
        const size_t nl_int_13_1 = ((size_t)UINTMAX_C(1));
        const size_t nl_binary_13 = (size_t)((uintmax_t)nl_int_13_0 + (uintmax_t)nl_int_13_1);
        const size_t nl_incoming_8 = nl_binary_13;
        *nl_field_ref_10 = nl_incoming_8;
        nl_if_value_1_16 = ((_Bool)1);
    } else {
        nl_if_value_1_16 = ((_Bool)0);
    }
    return nl_if_value_1_16;
}

static _Bool nl_fn_13(nl_type_12 *const nl_local_13, const size_t nl_local_14)
{
    (void)nl_local_13;
    (void)nl_local_14;
    nl_type_11 nl_result_3 = {.tag = 1};
    if (nl_try_heap_array(&nl_result_3.some, nl_local_14, sizeof(uint8_t)))
        nl_result_3.tag = 2;
    const nl_type_11 nl_matched_1_4 = nl_result_3;
    _Bool nl_match_value_1_4;
    switch (nl_matched_1_4.tag) {
    case 1: {
        nl_match_value_1_4 = ((_Bool)0);
        break;
    }
    case 2: {
        nl_heap_array nl_local_15 = nl_matched_1_4.some;
        (void)nl_local_15;
        _Bool nl_loan_result_2;
        {
            nl_heap_array *const nl_local_16 = &nl_local_15;
            (void)nl_local_16;
            nl_heap_array *const nl_actual_5_0 = nl_local_16;
            const nl_write_span_type_6 nl_span_5 = { (uint8_t *)nl_actual_5_0->data, nl_actual_5_0->length };
            (void)nl_span_5;
            const nl_write_span_type_6 nl_local_17 = nl_span_5;
            (void)nl_local_17;
            nl_heap_array *const nl_field_ref_9 = &(nl_local_13->f0);
            nl_heap_array *const nl_actual_10_0 = nl_field_ref_9;
            const nl_write_span_type_6 nl_span_10 = { (uint8_t *)nl_actual_10_0->data, nl_actual_10_0->length };
            (void)nl_span_10;
            const nl_write_span_type_6 nl_local_18 = nl_span_10;
            (void)nl_local_18;
            const nl_write_span_type_6 nl_actual_14_0 = nl_local_18;
            const size_t nl_span_length_14 = nl_actual_14_0.length;
            const size_t nl_int_17_0 = nl_span_length_14;
            const nl_write_span_type_6 nl_actual_16_0 = nl_local_17;
            const size_t nl_span_length_16 = nl_actual_16_0.length;
            const size_t nl_int_17_1 = nl_span_length_16;
            const _Bool nl_binary_17 = (_Bool)((uintmax_t)nl_int_17_0 <= (uintmax_t)nl_int_17_1);
            _Bool nl_if_value_3_18;
            if (nl_binary_17) {
                const nl_write_span_type_6 nl_actual_6_0 = nl_local_17;
                const size_t nl_actual_6_1 = ((size_t)UINTMAX_C(0));
                const nl_write_span_type_6 nl_actual_5_0 = nl_local_18;
                const size_t nl_span_length_5 = nl_actual_5_0.length;
                const size_t nl_actual_6_2 = nl_span_length_5;
                const nl_write_span_type_6 nl_span_6 = { nl_actual_6_2 ? nl_actual_6_0.data + nl_actual_6_1 : NULL, nl_actual_6_2 };
                (void)nl_span_6;
                const nl_write_span_type_6 nl_actual_8_0 = nl_span_6;
                const nl_write_span_type_6 nl_actual_8_1 = nl_local_18;
                if (nl_actual_8_0.length)
                    memmove(nl_actual_8_0.data, nl_actual_8_1.data, nl_actual_8_0.length * sizeof(*nl_actual_8_0.data));
                nl_if_value_3_18 = ((_Bool)1);
            } else {
                nl_if_value_3_18 = ((_Bool)0);
            }
            nl_loan_result_2 = nl_if_value_3_18;
        }
        const _Bool nl_local_19 = nl_loan_result_2;
        (void)nl_local_19;
        _Bool nl_if_value_2_22;
        if (nl_local_19) {
            nl_heap_array *const nl_field_ref_4 = &(nl_local_13->f0);
            const nl_heap_array nl_incoming_2 = nl_local_15;
            const nl_heap_array nl_replace_old_2 = *nl_field_ref_4;
            *nl_field_ref_4 = nl_incoming_2;
            nl_release_heap(nl_replace_old_2);
            nl_if_value_2_22 = ((_Bool)1);
        } else {
            nl_release_heap(nl_local_15);
            nl_if_value_2_22 = ((_Bool)0);
        }
        nl_match_value_1_4 = nl_if_value_2_22;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_4;
}

static _Bool nl_fn_10(nl_type_12 *const nl_local_7, const uint8_t nl_local_8)
{
    (void)nl_local_7;
    (void)nl_local_8;
    nl_type_12 *const nl_actual_2_0 = nl_local_7;
    const uint8_t nl_actual_2_1 = nl_local_8;
    const _Bool nl_call_2 = nl_fn_15(nl_actual_2_0, nl_actual_2_1);
    if (nl_call_2) {
        return ((_Bool)1);
    } else {
    }
    nl_type_12 *const nl_actual_8_0 = nl_local_7;
    const size_t nl_actual_8_1 = ((size_t)UINTMAX_C(4));
    const _Bool nl_call_8 = nl_fn_13(nl_actual_8_0, nl_actual_8_1);
    _Bool nl_if_value_1_11;
    if (nl_call_8) {
        nl_type_12 *const nl_actual_2_0 = nl_local_7;
        const uint8_t nl_actual_2_1 = nl_local_8;
        const _Bool nl_call_2 = nl_fn_15(nl_actual_2_0, nl_actual_2_1);
        nl_if_value_1_11 = nl_call_2;
    } else {
        nl_if_value_1_11 = ((_Bool)0);
    }
    return nl_if_value_1_11;
}

static size_t nl_fn_12(nl_type_12 *const nl_local_4)
{
    (void)nl_local_4;
    size_t nl_loop_value_3;
    size_t nl_loop_carry_3 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_5 = nl_loop_carry_3;
        (void)nl_local_5;
        const _Bool nl_binary_4 = nl_local_5 >= ((size_t)UINTMAX_C(3));
        if (nl_binary_4) {
            nl_loop_value_3 = nl_local_5;
            break;
        } else {
        }
        const _Bool nl_binary_10 = nl_local_5 == ((size_t)UINTMAX_C(0));
        uint8_t nl_if_value_2_11;
        if (nl_binary_10) {
            nl_if_value_2_11 = 65;
        } else {
            const _Bool nl_binary_4 = nl_local_5 == ((size_t)UINTMAX_C(1));
            uint8_t nl_if_value_3_5;
            if (nl_binary_4) {
                nl_if_value_3_5 = 66;
            } else {
                nl_if_value_3_5 = 67;
            }
            nl_if_value_2_11 = nl_if_value_3_5;
        }
        const uint8_t nl_local_6 = nl_if_value_2_11;
        (void)nl_local_6;
        nl_type_12 *const nl_actual_14_0 = nl_local_4;
        const uint8_t nl_actual_14_1 = nl_local_6;
        const _Bool nl_call_14 = nl_fn_10(nl_actual_14_0, nl_actual_14_1);
        if (nl_call_14) {
            const size_t nl_int_4_0 = nl_local_5;
            const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
            const size_t nl_loop_next_5_0 = nl_binary_4;
            nl_loop_carry_3 = nl_loop_next_5_0;
            continue;
        } else {
            nl_loop_value_3 = nl_local_5;
            break;
        }
    }
    return nl_loop_value_3;
}

static uint8_t nl_fn_14(const nl_type_12 *const nl_local_7, const size_t nl_local_8)
{
    (void)nl_local_7;
    (void)nl_local_8;
    const nl_heap_array *const nl_field_ref_3 = &(nl_local_7->f0);
    const nl_heap_array *const nl_actual_4_0 = nl_field_ref_3;
    const nl_read_span_type_6 nl_span_4 = { (uint8_t *)nl_actual_4_0->data, nl_actual_4_0->length };
    (void)nl_span_4;
    const nl_read_span_type_6 nl_local_9 = nl_span_4;
    (void)nl_local_9;
    const size_t *const nl_field_ref_8 = &(nl_local_7->f1);
    const size_t nl_read_9 = *nl_field_ref_8;
    const size_t nl_local_10 = nl_read_9;
    (void)nl_local_10;
    const nl_read_span_type_6 nl_actual_13_0 = nl_local_9;
    const size_t nl_span_length_13 = nl_actual_13_0.length;
    const size_t nl_local_11 = nl_span_length_13;
    (void)nl_local_11;
    const _Bool nl_binary_18 = nl_local_8 == nl_local_10;
    if (!(nl_binary_18)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_23 = nl_local_8 == ((size_t)UINTMAX_C(1));
    _Bool nl_if_value_1_24;
    if (nl_binary_23) {
        nl_if_value_1_24 = 1;
    } else {
        const _Bool nl_binary_4 = nl_local_8 == ((size_t)UINTMAX_C(3));
        nl_if_value_1_24 = nl_binary_4;
    }
    if (!(nl_if_value_1_24)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_29 = nl_local_11 >= nl_local_8;
    if (!(nl_binary_29)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_read_span_type_6 nl_actual_34_0 = nl_local_9;
    const size_t nl_actual_34_1 = ((size_t)UINTMAX_C(0));
    const uint8_t *const nl_span_34 = nl_actual_34_0.data + nl_actual_34_1;
    (void)nl_span_34;
    const uint8_t nl_read_35 = *nl_span_34;
    const uint8_t nl_local_12 = nl_read_35;
    (void)nl_local_12;
    const uint8_t nl_int_40_0 = nl_local_12;
    const uint8_t nl_int_40_1 = 65;
    const _Bool nl_binary_40 = (_Bool)((uintmax_t)nl_int_40_0 == (uintmax_t)nl_int_40_1);
    if (!(nl_binary_40)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_45 = nl_local_8 == ((size_t)UINTMAX_C(3));
    uint8_t nl_if_value_1_46;
    if (nl_binary_45) {
        const nl_read_span_type_6 nl_actual_4_0 = nl_local_9;
        const size_t nl_actual_4_1 = ((size_t)UINTMAX_C(1));
        const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
        (void)nl_span_4;
        const uint8_t nl_read_5 = *nl_span_4;
        const uint8_t nl_local_13 = nl_read_5;
        (void)nl_local_13;
        const uint8_t nl_int_10_0 = nl_local_13;
        const uint8_t nl_int_10_1 = 66;
        const _Bool nl_binary_10 = (_Bool)((uintmax_t)nl_int_10_0 == (uintmax_t)nl_int_10_1);
        if (!(nl_binary_10)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        const nl_read_span_type_6 nl_actual_15_0 = nl_local_9;
        const size_t nl_actual_15_1 = ((size_t)UINTMAX_C(2));
        const uint8_t *const nl_span_15 = nl_actual_15_0.data + nl_actual_15_1;
        (void)nl_span_15;
        const uint8_t nl_read_16 = *nl_span_15;
        const uint8_t nl_local_14 = nl_read_16;
        (void)nl_local_14;
        const uint8_t nl_int_21_0 = nl_local_14;
        const uint8_t nl_int_21_1 = 67;
        const _Bool nl_binary_21 = (_Bool)((uintmax_t)nl_int_21_0 == (uintmax_t)nl_int_21_1);
        if (!(nl_binary_21)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        nl_if_value_1_46 = 3;
    } else {
        nl_if_value_1_46 = 1;
    }
    return nl_if_value_1_46;
}

static uint8_t nl_fn_11(void)
{
    nl_type_11 nl_result_3 = {.tag = 1};
    if (nl_try_heap_array(&nl_result_3.some, ((size_t)UINTMAX_C(1)), sizeof(uint8_t)))
        nl_result_3.tag = 2;
    const nl_type_11 nl_matched_1_4 = nl_result_3;
    uint8_t nl_match_value_1_4;
    switch (nl_matched_1_4.tag) {
    case 1: {
        nl_match_value_1_4 = 0;
        break;
    }
    case 2: {
        const nl_heap_array nl_local_1 = nl_matched_1_4.some;
        (void)nl_local_1;
        const nl_heap_array nl_member_4 = nl_local_1;
        const size_t nl_member_6 = ((size_t)UINTMAX_C(0));
        const nl_type_12 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
        nl_type_12 nl_local_2 = nl_product_2;
        (void)nl_local_2;
        size_t nl_loan_result_9;
        {
            nl_type_12 *const nl_local_3 = &nl_local_2;
            (void)nl_local_3;
            nl_type_12 *const nl_actual_11_0 = nl_local_3;
            const size_t nl_call_11 = nl_fn_12(nl_actual_11_0);
            nl_loan_result_9 = nl_call_11;
        }
        const size_t nl_local_5 = nl_loan_result_9;
        (void)nl_local_5;
        uint8_t nl_loan_result_15;
        {
            const nl_type_12 *const nl_local_6 = &nl_local_2;
            (void)nl_local_6;
            const nl_type_12 *const nl_actual_17_0 = nl_local_6;
            const size_t nl_actual_17_1 = nl_local_5;
            const uint8_t nl_call_17 = nl_fn_14(nl_actual_17_0, nl_actual_17_1);
            nl_loan_result_15 = nl_call_17;
        }
        const uint8_t nl_local_13 = nl_loan_result_15;
        (void)nl_local_13;
        const nl_type_12 nl_pattern_23 = nl_local_2;
        const nl_heap_array nl_local_14 = nl_pattern_23.f0;
        (void)nl_local_14;
        const size_t nl_local_15 = nl_pattern_23.f1;
        (void)nl_local_15;
        nl_release_heap(nl_local_14);
        nl_match_value_1_4 = nl_local_13;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_4;
}


uint8_t append_three(void)
{
    return nl_fn_11();
}
