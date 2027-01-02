/* Generated from T2P08-direct.nl. Change that file, not this one.
 * newlangc 0.1.0 (P0 bootstrap), sources sha256:4526a0aaf9cb928e397f30f44fb81abc5215f9186c8ccb827bbe50fd29bb1aec
 * --emit-c-library --contracts=check */
#include "probe.h"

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
typedef struct { nl_heap_array f0; uint32_t f1; } nl_type_13;
_Static_assert(sizeof(nl_type_13) == 24 && _Alignof(nl_type_13) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_13, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_13, f1) == 16, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_heap_array some; }; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 24 && _Alignof(nl_type_12) == 8 && offsetof(nl_type_12, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_12, some) == 8 && sizeof(nl_heap_array) == 16 && _Alignof(nl_heap_array) == 8, "NewLang payload target layout");
typedef struct { const uint32_t *data; size_t length; } nl_read_span_type_10;
typedef struct { uint32_t *data; size_t length; } nl_write_span_type_10;
static uint32_t nl_fn_10(const _Bool nl_local_2);

static uint32_t nl_fn_10(const _Bool nl_local_2)
{
    (void)nl_local_2;
    size_t nl_if_value_1_3;
    if (nl_local_2) {
        nl_if_value_1_3 = ((size_t)UINTMAX_C(4));
    } else {
        nl_if_value_1_3 = ((size_t)UINTMAX_C(2));
    }
    nl_type_12 nl_result_4 = {.tag = 1};
    if (nl_try_heap_array(&nl_result_4.some, nl_if_value_1_3, sizeof(uint32_t)))
        nl_result_4.tag = 2;
    const nl_type_12 nl_matched_1_5 = nl_result_4;
    uint32_t nl_match_value_1_5;
    switch (nl_matched_1_5.tag) {
    case 1: {
        nl_match_value_1_5 = ((uint32_t)UINTMAX_C(8801));
        break;
    }
    case 2: {
        const nl_heap_array nl_local_3 = nl_matched_1_5.some;
        (void)nl_local_3;
        const nl_heap_array nl_member_4 = nl_local_3;
        const uint32_t nl_member_6 = ((uint32_t)UINTMAX_C(0));
        const nl_type_13 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
        const nl_type_13 nl_local_4 = nl_product_2;
        (void)nl_local_4;
        nl_type_13 nl_loop_value_12;
        nl_type_13 nl_loop_carry_12 = nl_local_4;
        size_t nl_if_value_2_11;
        if (nl_local_2) {
            nl_if_value_2_11 = ((size_t)UINTMAX_C(3));
        } else {
            nl_if_value_2_11 = ((size_t)UINTMAX_C(2));
        }
        size_t nl_loop_carry_12_1 = nl_if_value_2_11;
        for (;;) {
            nl_type_13 nl_local_5 = nl_loop_carry_12;
            (void)nl_local_5;
            const size_t nl_local_6 = nl_loop_carry_12_1;
            (void)nl_local_6;
            const size_t nl_left_4 = ((size_t)UINTMAX_C(0));
            const _Bool nl_binary_4 = nl_left_4 < nl_local_6;
            if (nl_binary_4) {
                const _Bool nl_binary_4 = nl_local_6 == ((size_t)UINTMAX_C(1));
                if (nl_binary_4) {
                    uint32_t nl_if_value_5_3;
                    if (nl_local_2) {
                        nl_if_value_5_3 = ((uint32_t)UINTMAX_C(103));
                    } else {
                        nl_if_value_5_3 = ((uint32_t)UINTMAX_C(101));
                    }
                    const uint32_t nl_local_7 = nl_if_value_5_3;
                    (void)nl_local_7;
                    {
                        nl_type_13 *const nl_local_8 = &nl_local_5;
                        (void)nl_local_8;
                        nl_heap_array *const nl_field_ref_9 = &(nl_local_8->f0);
                        nl_heap_array *const nl_actual_10_0 = nl_field_ref_9;
                        const nl_write_span_type_10 nl_span_10 = { (uint32_t *)nl_actual_10_0->data, nl_actual_10_0->length };
                        (void)nl_span_10;
                        const nl_write_span_type_10 nl_local_9 = nl_span_10;
                        (void)nl_local_9;
                        const size_t nl_int_16_0 = ((size_t)UINTMAX_C(0));
                        const nl_write_span_type_10 nl_actual_15_0 = nl_local_9;
                        const size_t nl_span_length_15 = nl_actual_15_0.length;
                        const size_t nl_int_16_1 = nl_span_length_15;
                        const _Bool nl_binary_16 = (_Bool)((uintmax_t)nl_int_16_0 < (uintmax_t)nl_int_16_1);
                        if (nl_binary_16) {
                            const nl_write_span_type_10 nl_actual_5_0 = nl_local_9;
                            const size_t nl_actual_5_1 = ((size_t)UINTMAX_C(0));
                            uint32_t *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
                            (void)nl_span_5;
                            const uint32_t nl_incoming_2 = nl_local_7;
                            *nl_span_5 = nl_incoming_2;
                            uint32_t *const nl_field_ref_10 = &(nl_local_8->f1);
                            const uint32_t nl_incoming_8 = nl_local_7;
                            *nl_field_ref_10 = nl_incoming_8;
                        } else {
                        }
                    }
                    const nl_type_13 nl_loop_next_21_0 = nl_local_5;
                    const size_t nl_loop_next_21_1 = ((size_t)UINTMAX_C(0));
                    nl_loop_carry_12 = nl_loop_next_21_0;
                    nl_loop_carry_12_1 = nl_loop_next_21_1;
                    continue;
                } else {
                    const uint32_t nl_local_7 = ((uint32_t)UINTMAX_C(99));
                    (void)nl_local_7;
                    {
                        nl_type_13 *const nl_local_8 = &nl_local_5;
                        (void)nl_local_8;
                        nl_heap_array *const nl_field_ref_8 = &(nl_local_8->f0);
                        nl_heap_array *const nl_actual_9_0 = nl_field_ref_8;
                        const nl_write_span_type_10 nl_span_9 = { (uint32_t *)nl_actual_9_0->data, nl_actual_9_0->length };
                        (void)nl_span_9;
                        const nl_write_span_type_10 nl_local_9 = nl_span_9;
                        (void)nl_local_9;
                        const size_t nl_int_15_0 = ((size_t)UINTMAX_C(0));
                        const nl_write_span_type_10 nl_actual_14_0 = nl_local_9;
                        const size_t nl_span_length_14 = nl_actual_14_0.length;
                        const size_t nl_int_15_1 = nl_span_length_14;
                        const _Bool nl_binary_15 = (_Bool)((uintmax_t)nl_int_15_0 < (uintmax_t)nl_int_15_1);
                        if (nl_binary_15) {
                            const nl_write_span_type_10 nl_actual_5_0 = nl_local_9;
                            const size_t nl_actual_5_1 = ((size_t)UINTMAX_C(0));
                            uint32_t *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
                            (void)nl_span_5;
                            const uint32_t nl_incoming_2 = nl_local_7;
                            *nl_span_5 = nl_incoming_2;
                            uint32_t *const nl_field_ref_10 = &(nl_local_8->f1);
                            const uint32_t nl_incoming_8 = nl_local_7;
                            *nl_field_ref_10 = nl_incoming_8;
                        } else {
                        }
                    }
                    const nl_type_13 nl_loop_next_22_0 = nl_local_5;
                    const size_t nl_int_21_0 = nl_local_6;
                    const size_t nl_int_21_1 = ((size_t)UINTMAX_C(1));
                    const size_t nl_binary_21 = (size_t)((uintmax_t)nl_int_21_0 - (uintmax_t)nl_int_21_1);
                    const size_t nl_loop_next_22_1 = nl_binary_21;
                    nl_loop_carry_12 = nl_loop_next_22_0;
                    nl_loop_carry_12_1 = nl_loop_next_22_1;
                    continue;
                }
            } else {
                nl_loop_value_12 = nl_local_5;
                break;
            }
        }
        nl_type_13 nl_local_5 = nl_loop_value_12;
        (void)nl_local_5;
        uint32_t nl_loan_result_15;
        {
            const nl_type_13 *const nl_local_6 = &nl_local_5;
            (void)nl_local_6;
            const nl_heap_array *const nl_field_ref_18 = &(nl_local_6->f0);
            const nl_heap_array *const nl_actual_19_0 = nl_field_ref_18;
            const nl_read_span_type_10 nl_span_19 = { (uint32_t *)nl_actual_19_0->data, nl_actual_19_0->length };
            (void)nl_span_19;
            const nl_read_span_type_10 nl_local_7 = nl_span_19;
            (void)nl_local_7;
            const uint32_t *const nl_field_ref_23 = &(nl_local_6->f1);
            const uint32_t nl_read_24 = *nl_field_ref_23;
            const uint32_t nl_local_8 = nl_read_24;
            (void)nl_local_8;
            const size_t nl_int_30_0 = ((size_t)UINTMAX_C(0));
            const nl_read_span_type_10 nl_actual_29_0 = nl_local_7;
            const size_t nl_span_length_29 = nl_actual_29_0.length;
            const size_t nl_int_30_1 = nl_span_length_29;
            const _Bool nl_binary_30 = (_Bool)((uintmax_t)nl_int_30_0 < (uintmax_t)nl_int_30_1);
            uint32_t nl_if_value_3_31;
            if (nl_binary_30) {
                const nl_read_span_type_10 nl_actual_4_0 = nl_local_7;
                const size_t nl_actual_4_1 = ((size_t)UINTMAX_C(0));
                const uint32_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
                (void)nl_span_4;
                const uint32_t nl_read_5 = *nl_span_4;
                const uint32_t nl_local_9 = nl_read_5;
                (void)nl_local_9;
                const uint32_t nl_int_10_0 = nl_local_9;
                const uint32_t nl_int_10_1 = nl_local_8;
                const _Bool nl_binary_10 = (_Bool)((uintmax_t)nl_int_10_0 == (uintmax_t)nl_int_10_1);
                uint32_t nl_if_value_4_11;
                if (nl_binary_10) {
                    nl_if_value_4_11 = nl_local_9;
                } else {
                    nl_if_value_4_11 = ((uint32_t)UINTMAX_C(9904));
                }
                nl_if_value_3_31 = nl_if_value_4_11;
            } else {
                nl_if_value_3_31 = ((uint32_t)UINTMAX_C(0));
            }
            nl_loan_result_15 = nl_if_value_3_31;
        }
        const uint32_t nl_local_9 = nl_loan_result_15;
        (void)nl_local_9;
        const nl_type_13 nl_pattern_35 = nl_local_5;
        const nl_heap_array nl_local_10 = nl_pattern_35.f0;
        (void)nl_local_10;
        const uint32_t nl_local_11 = nl_pattern_35.f1;
        (void)nl_local_11;
        nl_release_heap(nl_local_10);
        nl_match_value_1_5 = nl_local_9;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_5;
}


uint32_t r_observe(bool nl_a0)
{
    return nl_fn_10(nl_a0);
}
