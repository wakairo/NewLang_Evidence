/* Generated from T2P03-direct.nl. Change that file, not this one.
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
typedef struct { nl_heap_array f0; size_t f1; } nl_type_13;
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
        nl_if_value_1_3 = ((size_t)UINTMAX_C(2));
    } else {
        nl_if_value_1_3 = ((size_t)UINTMAX_C(1));
    }
    nl_type_12 nl_result_4 = {.tag = 1};
    if (nl_try_heap_array(&nl_result_4.some, nl_if_value_1_3, sizeof(uint32_t)))
        nl_result_4.tag = 2;
    const nl_type_12 nl_matched_1_5 = nl_result_4;
    uint32_t nl_match_value_1_5;
    switch (nl_matched_1_5.tag) {
    case 1: {
        nl_match_value_1_5 = ((uint32_t)UINTMAX_C(8301));
        break;
    }
    case 2: {
        const nl_heap_array nl_local_3 = nl_matched_1_5.some;
        (void)nl_local_3;
        const nl_heap_array nl_member_4 = nl_local_3;
        const size_t nl_member_6 = ((size_t)UINTMAX_C(0));
        const nl_type_13 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
        const nl_type_13 nl_local_4 = nl_product_2;
        (void)nl_local_4;
        uint32_t nl_loop_value_12;
        nl_type_13 nl_loop_carry_12 = nl_local_4;
        size_t nl_if_value_2_11;
        if (nl_local_2) {
            nl_if_value_2_11 = ((size_t)UINTMAX_C(4));
        } else {
            nl_if_value_2_11 = ((size_t)UINTMAX_C(3));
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
                uint32_t nl_if_value_4_5;
                if (nl_binary_4) {
                    nl_if_value_4_5 = ((uint32_t)UINTMAX_C(37));
                } else {
                    nl_if_value_4_5 = ((uint32_t)UINTMAX_C(12));
                }
                const uint32_t nl_local_7 = nl_if_value_4_5;
                (void)nl_local_7;
                _Bool nl_loan_result_8;
                {
                    const nl_type_13 *const nl_local_8 = &nl_local_5;
                    (void)nl_local_8;
                    const nl_heap_array *const nl_field_ref_11 = &(nl_local_8->f0);
                    const nl_heap_array *const nl_actual_12_0 = nl_field_ref_11;
                    const nl_read_span_type_10 nl_span_12 = { (uint32_t *)nl_actual_12_0->data, nl_actual_12_0->length };
                    (void)nl_span_12;
                    const nl_read_span_type_10 nl_local_9 = nl_span_12;
                    (void)nl_local_9;
                    const size_t *const nl_field_ref_16 = &(nl_local_8->f1);
                    const size_t nl_read_17 = *nl_field_ref_16;
                    const size_t nl_local_10 = nl_read_17;
                    (void)nl_local_10;
                    const size_t nl_int_23_0 = nl_local_10;
                    const nl_read_span_type_10 nl_actual_22_0 = nl_local_9;
                    const size_t nl_span_length_22 = nl_actual_22_0.length;
                    const size_t nl_int_23_1 = nl_span_length_22;
                    const _Bool nl_binary_23 = (_Bool)((uintmax_t)nl_int_23_0 < (uintmax_t)nl_int_23_1);
                    nl_loan_result_8 = nl_binary_23;
                }
                const _Bool nl_local_11 = nl_loan_result_8;
                (void)nl_local_11;
                if (nl_local_11) {
                    {
                        nl_type_13 *const nl_local_12 = &nl_local_5;
                        (void)nl_local_12;
                        nl_heap_array *const nl_field_ref_5 = &(nl_local_12->f0);
                        nl_heap_array *const nl_actual_6_0 = nl_field_ref_5;
                        const nl_write_span_type_10 nl_span_6 = { (uint32_t *)nl_actual_6_0->data, nl_actual_6_0->length };
                        (void)nl_span_6;
                        const nl_write_span_type_10 nl_local_13 = nl_span_6;
                        (void)nl_local_13;
                        size_t *const nl_field_ref_10 = &(nl_local_12->f1);
                        const size_t nl_read_11 = *nl_field_ref_10;
                        const size_t nl_local_14 = nl_read_11;
                        (void)nl_local_14;
                        const size_t nl_int_17_0 = nl_local_14;
                        const nl_write_span_type_10 nl_actual_16_0 = nl_local_13;
                        const size_t nl_span_length_16 = nl_actual_16_0.length;
                        const size_t nl_int_17_1 = nl_span_length_16;
                        const _Bool nl_binary_17 = (_Bool)((uintmax_t)nl_int_17_0 < (uintmax_t)nl_int_17_1);
                        if (nl_binary_17) {
                            const nl_write_span_type_10 nl_actual_5_0 = nl_local_13;
                            const size_t nl_actual_5_1 = nl_local_14;
                            uint32_t *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
                            (void)nl_span_5;
                            const uint32_t nl_incoming_2 = nl_local_7;
                            *nl_span_5 = nl_incoming_2;
                            size_t *const nl_field_ref_10 = &(nl_local_12->f1);
                            const size_t nl_int_13_0 = nl_local_14;
                            const size_t nl_int_13_1 = ((size_t)UINTMAX_C(1));
                            const size_t nl_binary_13 = (size_t)((uintmax_t)nl_int_13_0 + (uintmax_t)nl_int_13_1);
                            const size_t nl_incoming_8 = nl_binary_13;
                            *nl_field_ref_10 = nl_incoming_8;
                        } else {
                        }
                    }
                    const nl_type_13 nl_loop_next_24_0 = nl_local_5;
                    const size_t nl_int_23_0 = nl_local_6;
                    const size_t nl_int_23_1 = ((size_t)UINTMAX_C(1));
                    const size_t nl_binary_23 = (size_t)((uintmax_t)nl_int_23_0 - (uintmax_t)nl_int_23_1);
                    const size_t nl_loop_next_24_1 = nl_binary_23;
                    nl_loop_carry_12 = nl_loop_next_24_0;
                    nl_loop_carry_12_1 = nl_loop_next_24_1;
                    continue;
                } else {
                    {
                        nl_type_13 *const nl_local_12 = &nl_local_5;
                        (void)nl_local_12;
                        size_t nl_block_result_4;
                        {
                            nl_heap_array *const nl_field_ref_6 = &(nl_local_12->f0);
                            nl_heap_array *const nl_actual_7_0 = nl_field_ref_6;
                            const nl_write_span_type_10 nl_span_7 = { (uint32_t *)nl_actual_7_0->data, nl_actual_7_0->length };
                            (void)nl_span_7;
                            const nl_write_span_type_10 nl_local_13 = nl_span_7;
                            (void)nl_local_13;
                            const nl_write_span_type_10 nl_actual_11_0 = nl_local_13;
                            const size_t nl_span_length_11 = nl_actual_11_0.length;
                            nl_block_result_4 = nl_span_length_11;
                        }
                        const size_t nl_local_14 = nl_block_result_4;
                        (void)nl_local_14;
                        const _Bool nl_binary_16 = nl_local_14 < ((size_t)UINTMAX_C(12));
                        if (nl_binary_16) {
                            const size_t nl_int_4_0 = nl_local_14;
                            const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                            const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                            nl_type_12 nl_result_5 = {.tag = 1};
                            if (nl_try_heap_array(&nl_result_5.some, nl_binary_4, sizeof(uint32_t)))
                                nl_result_5.tag = 2;
                            const nl_type_12 nl_matched_7_6 = nl_result_5;
                            if (nl_matched_7_6.tag == 1) {
                            }
                            else if (nl_matched_7_6.tag == 2) {
                                nl_heap_array nl_local_15 = nl_matched_7_6.some;
                                (void)nl_local_15;
                                _Bool nl_loan_result_2;
                                {
                                    nl_heap_array *const nl_local_16 = &nl_local_15;
                                    (void)nl_local_16;
                                    nl_heap_array *const nl_actual_5_0 = nl_local_16;
                                    const nl_write_span_type_10 nl_span_5 = { (uint32_t *)nl_actual_5_0->data, nl_actual_5_0->length };
                                    (void)nl_span_5;
                                    const nl_write_span_type_10 nl_local_17 = nl_span_5;
                                    (void)nl_local_17;
                                    nl_heap_array *const nl_field_ref_9 = &(nl_local_12->f0);
                                    nl_heap_array *const nl_actual_10_0 = nl_field_ref_9;
                                    const nl_write_span_type_10 nl_span_10 = { (uint32_t *)nl_actual_10_0->data, nl_actual_10_0->length };
                                    (void)nl_span_10;
                                    const nl_write_span_type_10 nl_local_18 = nl_span_10;
                                    (void)nl_local_18;
                                    const nl_write_span_type_10 nl_actual_14_0 = nl_local_18;
                                    const size_t nl_span_length_14 = nl_actual_14_0.length;
                                    const size_t nl_int_17_0 = nl_span_length_14;
                                    const nl_write_span_type_10 nl_actual_16_0 = nl_local_17;
                                    const size_t nl_span_length_16 = nl_actual_16_0.length;
                                    const size_t nl_int_17_1 = nl_span_length_16;
                                    const _Bool nl_binary_17 = (_Bool)((uintmax_t)nl_int_17_0 <= (uintmax_t)nl_int_17_1);
                                    _Bool nl_if_value_9_18;
                                    if (nl_binary_17) {
                                        const nl_write_span_type_10 nl_actual_6_0 = nl_local_17;
                                        const size_t nl_actual_6_1 = ((size_t)UINTMAX_C(0));
                                        const nl_write_span_type_10 nl_actual_5_0 = nl_local_18;
                                        const size_t nl_span_length_5 = nl_actual_5_0.length;
                                        const size_t nl_actual_6_2 = nl_span_length_5;
                                        const nl_write_span_type_10 nl_span_6 = { nl_actual_6_2 ? nl_actual_6_0.data + nl_actual_6_1 : NULL, nl_actual_6_2 };
                                        (void)nl_span_6;
                                        const nl_write_span_type_10 nl_actual_8_0 = nl_span_6;
                                        const nl_write_span_type_10 nl_actual_8_1 = nl_local_18;
                                        if (nl_actual_8_0.length)
                                            memmove(nl_actual_8_0.data, nl_actual_8_1.data, nl_actual_8_0.length * sizeof(*nl_actual_8_0.data));
                                        nl_if_value_9_18 = ((_Bool)1);
                                    } else {
                                        nl_if_value_9_18 = ((_Bool)0);
                                    }
                                    nl_loan_result_2 = nl_if_value_9_18;
                                }
                                const _Bool nl_local_19 = nl_loan_result_2;
                                (void)nl_local_19;
                                if (nl_local_19) {
                                    nl_heap_array *const nl_field_ref_4 = &(nl_local_12->f0);
                                    const nl_heap_array nl_incoming_2 = nl_local_15;
                                    const nl_heap_array nl_replace_old_2 = *nl_field_ref_4;
                                    *nl_field_ref_4 = nl_incoming_2;
                                    const nl_heap_array nl_local_20 = nl_replace_old_2;
                                    (void)nl_local_20;
                                    nl_release_heap(nl_local_20);
                                } else {
                                    nl_release_heap(nl_local_15);
                                }
                            }
                            else { abort(); }
                        } else {
                        }
                    }
                    {
                        nl_type_13 *const nl_local_15 = &nl_local_5;
                        (void)nl_local_15;
                        nl_heap_array *const nl_field_ref_22 = &(nl_local_15->f0);
                        nl_heap_array *const nl_actual_23_0 = nl_field_ref_22;
                        const nl_write_span_type_10 nl_span_23 = { (uint32_t *)nl_actual_23_0->data, nl_actual_23_0->length };
                        (void)nl_span_23;
                        const nl_write_span_type_10 nl_local_16 = nl_span_23;
                        (void)nl_local_16;
                        size_t *const nl_field_ref_27 = &(nl_local_15->f1);
                        const size_t nl_read_28 = *nl_field_ref_27;
                        const size_t nl_local_17 = nl_read_28;
                        (void)nl_local_17;
                        const size_t nl_int_34_0 = nl_local_17;
                        const nl_write_span_type_10 nl_actual_33_0 = nl_local_16;
                        const size_t nl_span_length_33 = nl_actual_33_0.length;
                        const size_t nl_int_34_1 = nl_span_length_33;
                        const _Bool nl_binary_34 = (_Bool)((uintmax_t)nl_int_34_0 < (uintmax_t)nl_int_34_1);
                        if (nl_binary_34) {
                            const nl_write_span_type_10 nl_actual_5_0 = nl_local_16;
                            const size_t nl_actual_5_1 = nl_local_17;
                            uint32_t *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
                            (void)nl_span_5;
                            const uint32_t nl_incoming_2 = nl_local_7;
                            *nl_span_5 = nl_incoming_2;
                            size_t *const nl_field_ref_10 = &(nl_local_15->f1);
                            const size_t nl_int_13_0 = nl_local_17;
                            const size_t nl_int_13_1 = ((size_t)UINTMAX_C(1));
                            const size_t nl_binary_13 = (size_t)((uintmax_t)nl_int_13_0 + (uintmax_t)nl_int_13_1);
                            const size_t nl_incoming_8 = nl_binary_13;
                            *nl_field_ref_10 = nl_incoming_8;
                        } else {
                        }
                    }
                    const nl_type_13 nl_loop_next_41_0 = nl_local_5;
                    const size_t nl_int_40_0 = nl_local_6;
                    const size_t nl_int_40_1 = ((size_t)UINTMAX_C(1));
                    const size_t nl_binary_40 = (size_t)((uintmax_t)nl_int_40_0 - (uintmax_t)nl_int_40_1);
                    const size_t nl_loop_next_41_1 = nl_binary_40;
                    nl_loop_carry_12 = nl_loop_next_41_0;
                    nl_loop_carry_12_1 = nl_loop_next_41_1;
                    continue;
                }
            } else {
                uint32_t nl_loan_result_2;
                {
                    const nl_type_13 *const nl_local_7 = &nl_local_5;
                    (void)nl_local_7;
                    const nl_heap_array *const nl_field_ref_5 = &(nl_local_7->f0);
                    const nl_heap_array *const nl_actual_6_0 = nl_field_ref_5;
                    const nl_read_span_type_10 nl_span_6 = { (uint32_t *)nl_actual_6_0->data, nl_actual_6_0->length };
                    (void)nl_span_6;
                    const nl_read_span_type_10 nl_local_8 = nl_span_6;
                    (void)nl_local_8;
                    const size_t *const nl_field_ref_10 = &(nl_local_7->f1);
                    const size_t nl_read_11 = *nl_field_ref_10;
                    const size_t nl_local_9 = nl_read_11;
                    (void)nl_local_9;
                    const size_t nl_left_16 = ((size_t)UINTMAX_C(0));
                    const _Bool nl_binary_16 = nl_left_16 < nl_local_9;
                    _Bool nl_if_value_5_17;
                    if (nl_binary_16) {
                        const _Bool nl_binary_4 = nl_local_9 <= ((size_t)UINTMAX_C(12));
                        nl_if_value_5_17 = nl_binary_4;
                    } else {
                        nl_if_value_5_17 = 0;
                    }
                    uint32_t nl_if_value_5_18;
                    if (nl_if_value_5_17) {
                        const size_t nl_int_4_0 = nl_local_9;
                        const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                        const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 - (uintmax_t)nl_int_4_1);
                        const size_t nl_local_10 = nl_binary_4;
                        (void)nl_local_10;
                        const size_t nl_int_10_0 = nl_local_10;
                        const nl_read_span_type_10 nl_actual_9_0 = nl_local_8;
                        const size_t nl_span_length_9 = nl_actual_9_0.length;
                        const size_t nl_int_10_1 = nl_span_length_9;
                        const _Bool nl_binary_10 = (_Bool)((uintmax_t)nl_int_10_0 < (uintmax_t)nl_int_10_1);
                        _Bool nl_if_value_6_11;
                        if (nl_binary_10) {
                            const size_t nl_int_5_0 = ((size_t)UINTMAX_C(0));
                            const nl_read_span_type_10 nl_actual_4_0 = nl_local_8;
                            const size_t nl_span_length_4 = nl_actual_4_0.length;
                            const size_t nl_int_5_1 = nl_span_length_4;
                            const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
                            nl_if_value_6_11 = nl_binary_5;
                        } else {
                            nl_if_value_6_11 = 0;
                        }
                        uint32_t nl_if_value_6_12;
                        if (nl_if_value_6_11) {
                            const nl_read_span_type_10 nl_actual_4_0 = nl_local_8;
                            const size_t nl_actual_4_1 = ((size_t)UINTMAX_C(0));
                            const uint32_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
                            (void)nl_span_4;
                            const uint32_t nl_read_5 = *nl_span_4;
                            const uint32_t nl_local_11 = nl_read_5;
                            (void)nl_local_11;
                            const nl_read_span_type_10 nl_actual_10_0 = nl_local_8;
                            const size_t nl_actual_10_1 = nl_local_10;
                            const uint32_t *const nl_span_10 = nl_actual_10_0.data + nl_actual_10_1;
                            (void)nl_span_10;
                            const uint32_t nl_read_11 = *nl_span_10;
                            const uint32_t nl_local_12 = nl_read_11;
                            (void)nl_local_12;
                            const uint32_t nl_int_16_0 = nl_local_11;
                            const uint32_t nl_int_16_1 = ((uint32_t)UINTMAX_C(60));
                            const _Bool nl_binary_16 = (_Bool)((uintmax_t)nl_int_16_0 <= (uintmax_t)nl_int_16_1);
                            _Bool nl_if_value_7_17;
                            if (nl_binary_16) {
                                const uint32_t nl_int_4_0 = nl_local_12;
                                const uint32_t nl_int_4_1 = ((uint32_t)UINTMAX_C(60));
                                const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 <= (uintmax_t)nl_int_4_1);
                                nl_if_value_7_17 = nl_binary_4;
                            } else {
                                nl_if_value_7_17 = 0;
                            }
                            uint32_t nl_if_value_7_18;
                            if (nl_if_value_7_17) {
                                const uint32_t nl_int_5_0 = (uint32_t)nl_local_9;
                                const uint32_t nl_int_5_1 = ((uint32_t)UINTMAX_C(1000));
                                const uint32_t nl_binary_5 = (uint32_t)((uintmax_t)nl_int_5_0 * (uintmax_t)nl_int_5_1);
                                const uint32_t nl_local_13 = nl_binary_5;
                                (void)nl_local_13;
                                const uint32_t nl_int_10_0 = nl_local_11;
                                const uint32_t nl_int_10_1 = ((uint32_t)UINTMAX_C(64));
                                const uint32_t nl_binary_10 = (uint32_t)((uintmax_t)nl_int_10_0 * (uintmax_t)nl_int_10_1);
                                const uint32_t nl_local_14 = nl_binary_10;
                                (void)nl_local_14;
                                const uint32_t nl_int_15_0 = nl_local_13;
                                const uint32_t nl_int_15_1 = nl_local_14;
                                const uint32_t nl_binary_15 = (uint32_t)((uintmax_t)nl_int_15_0 + (uintmax_t)nl_int_15_1);
                                const uint32_t nl_local_15 = nl_binary_15;
                                (void)nl_local_15;
                                const uint32_t nl_int_20_0 = nl_local_15;
                                const uint32_t nl_int_20_1 = nl_local_12;
                                const uint32_t nl_binary_20 = (uint32_t)((uintmax_t)nl_int_20_0 + (uintmax_t)nl_int_20_1);
                                nl_if_value_7_18 = nl_binary_20;
                            } else {
                                nl_if_value_7_18 = ((uint32_t)UINTMAX_C(9908));
                            }
                            nl_if_value_6_12 = nl_if_value_7_18;
                        } else {
                            nl_if_value_6_12 = ((uint32_t)UINTMAX_C(9907));
                        }
                        nl_if_value_5_18 = nl_if_value_6_12;
                    } else {
                        nl_if_value_5_18 = ((uint32_t)UINTMAX_C(0));
                    }
                    nl_loan_result_2 = nl_if_value_5_18;
                }
                const uint32_t nl_local_10 = nl_loan_result_2;
                (void)nl_local_10;
                const nl_type_13 nl_pattern_22 = nl_local_5;
                const nl_heap_array nl_local_11 = nl_pattern_22.f0;
                (void)nl_local_11;
                const size_t nl_local_12 = nl_pattern_22.f1;
                (void)nl_local_12;
                nl_release_heap(nl_local_11);
                nl_loop_value_12 = nl_local_10;
                break;
            }
        }
        nl_match_value_1_5 = nl_loop_value_12;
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
