/* Generated from T2P06-direct.nl. Change that file, not this one.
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
typedef struct { nl_heap_array f0; nl_heap_array f1; uint32_t f2; } nl_type_13;
_Static_assert(sizeof(nl_type_13) == 40 && _Alignof(nl_type_13) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_13, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_13, f1) == 16, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_13, f2) == 32, "NewLang nominal field layout");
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
        nl_if_value_1_3 = ((size_t)UINTMAX_C(3));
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
        nl_match_value_1_5 = ((uint32_t)UINTMAX_C(8601));
        break;
    }
    case 2: {
        nl_heap_array nl_local_3 = nl_matched_1_5.some;
        (void)nl_local_3;
        size_t nl_if_value_2_3;
        if (nl_local_2) {
            nl_if_value_2_3 = ((size_t)UINTMAX_C(2));
        } else {
            nl_if_value_2_3 = ((size_t)UINTMAX_C(1));
        }
        nl_type_12 nl_result_4 = {.tag = 1};
        if (nl_try_heap_array(&nl_result_4.some, nl_if_value_2_3, sizeof(uint32_t)))
            nl_result_4.tag = 2;
        const nl_type_12 nl_matched_2_5 = nl_result_4;
        uint32_t nl_match_value_2_5;
        switch (nl_matched_2_5.tag) {
        case 1: {
            nl_release_heap(nl_local_3);
            nl_match_value_2_5 = ((uint32_t)UINTMAX_C(8602));
            break;
        }
        case 2: {
            nl_heap_array nl_local_4 = nl_matched_2_5.some;
            (void)nl_local_4;
            uint32_t nl_if_value_3_3;
            if (nl_local_2) {
                nl_if_value_3_3 = ((uint32_t)UINTMAX_C(43));
            } else {
                nl_if_value_3_3 = ((uint32_t)UINTMAX_C(41));
            }
            const uint32_t nl_local_5 = nl_if_value_3_3;
            (void)nl_local_5;
            {
                nl_heap_array *const nl_local_6 = &nl_local_3;
                (void)nl_local_6;
                nl_heap_array *const nl_actual_9_0 = nl_local_6;
                const nl_write_span_type_10 nl_span_9 = { (uint32_t *)nl_actual_9_0->data, nl_actual_9_0->length };
                (void)nl_span_9;
                const nl_write_span_type_10 nl_local_7 = nl_span_9;
                (void)nl_local_7;
                const size_t nl_int_15_0 = ((size_t)UINTMAX_C(0));
                const nl_write_span_type_10 nl_actual_14_0 = nl_local_7;
                const size_t nl_span_length_14 = nl_actual_14_0.length;
                const size_t nl_int_15_1 = nl_span_length_14;
                const _Bool nl_binary_15 = (_Bool)((uintmax_t)nl_int_15_0 < (uintmax_t)nl_int_15_1);
                if (nl_binary_15) {
                    const nl_write_span_type_10 nl_actual_5_0 = nl_local_7;
                    const size_t nl_actual_5_1 = ((size_t)UINTMAX_C(0));
                    uint32_t *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
                    (void)nl_span_5;
                    const uint32_t nl_incoming_2 = nl_local_5;
                    *nl_span_5 = nl_incoming_2;
                } else {
                }
            }
            {
                nl_heap_array *const nl_local_8 = &nl_local_4;
                (void)nl_local_8;
                nl_heap_array *const nl_actual_21_0 = nl_local_8;
                const nl_write_span_type_10 nl_span_21 = { (uint32_t *)nl_actual_21_0->data, nl_actual_21_0->length };
                (void)nl_span_21;
                const nl_write_span_type_10 nl_local_9 = nl_span_21;
                (void)nl_local_9;
                const size_t nl_int_27_0 = ((size_t)UINTMAX_C(0));
                const nl_write_span_type_10 nl_actual_26_0 = nl_local_9;
                const size_t nl_span_length_26 = nl_actual_26_0.length;
                const size_t nl_int_27_1 = nl_span_length_26;
                const _Bool nl_binary_27 = (_Bool)((uintmax_t)nl_int_27_0 < (uintmax_t)nl_int_27_1);
                if (nl_binary_27) {
                    const nl_write_span_type_10 nl_actual_5_0 = nl_local_9;
                    const size_t nl_actual_5_1 = ((size_t)UINTMAX_C(0));
                    uint32_t *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
                    (void)nl_span_5;
                    const uint32_t nl_incoming_2 = ((uint32_t)UINTMAX_C(61));
                    *nl_span_5 = nl_incoming_2;
                } else {
                }
            }
            const nl_heap_array nl_member_32 = nl_local_3;
            const nl_heap_array nl_member_34 = nl_local_4;
            const uint32_t nl_member_36 = nl_local_5;
            const nl_type_13 nl_product_30 = { .f0 = nl_member_32, .f1 = nl_member_34, .f2 = nl_member_36, };
            const nl_type_13 nl_local_10 = nl_product_30;
            (void)nl_local_10;
            nl_type_13 nl_loop_value_42;
            nl_type_13 nl_loop_carry_42 = nl_local_10;
            size_t nl_if_value_3_41;
            if (nl_local_2) {
                nl_if_value_3_41 = ((size_t)UINTMAX_C(2));
            } else {
                nl_if_value_3_41 = ((size_t)UINTMAX_C(1));
            }
            size_t nl_loop_carry_42_1 = nl_if_value_3_41;
            for (;;) {
                nl_type_13 nl_local_11 = nl_loop_carry_42;
                (void)nl_local_11;
                const size_t nl_local_12 = nl_loop_carry_42_1;
                (void)nl_local_12;
                const _Bool nl_binary_4 = nl_local_12 == ((size_t)UINTMAX_C(1));
                if (nl_binary_4) {
                    size_t nl_if_value_5_3;
                    if (nl_local_2) {
                        nl_if_value_5_3 = ((size_t)UINTMAX_C(6));
                    } else {
                        nl_if_value_5_3 = ((size_t)UINTMAX_C(4));
                    }
                    nl_type_12 nl_result_4 = {.tag = 1};
                    if (nl_try_heap_array(&nl_result_4.some, nl_if_value_5_3, sizeof(uint32_t)))
                        nl_result_4.tag = 2;
                    const nl_type_12 nl_matched_5_5 = nl_result_4;
                    if (nl_matched_5_5.tag == 1) {
                    }
                    else if (nl_matched_5_5.tag == 2) {
                        const nl_heap_array nl_local_13 = nl_matched_5_5.some;
                        (void)nl_local_13;
                        {
                            nl_type_13 *const nl_local_14 = &nl_local_11;
                            (void)nl_local_14;
                            nl_heap_array *const nl_field_ref_6 = &(nl_local_14->f1);
                            const nl_heap_array nl_incoming_4 = nl_local_13;
                            const nl_heap_array nl_replace_old_4 = *nl_field_ref_6;
                            *nl_field_ref_6 = nl_incoming_4;
                            const nl_heap_array nl_local_15 = nl_replace_old_4;
                            (void)nl_local_15;
                            nl_release_heap(nl_local_15);
                            nl_heap_array *const nl_field_ref_14 = &(nl_local_14->f1);
                            nl_heap_array *const nl_actual_15_0 = nl_field_ref_14;
                            const nl_write_span_type_10 nl_span_15 = { (uint32_t *)nl_actual_15_0->data, nl_actual_15_0->length };
                            (void)nl_span_15;
                            const nl_write_span_type_10 nl_local_16 = nl_span_15;
                            (void)nl_local_16;
                            const size_t nl_int_21_0 = ((size_t)UINTMAX_C(0));
                            const nl_write_span_type_10 nl_actual_20_0 = nl_local_16;
                            const size_t nl_span_length_20 = nl_actual_20_0.length;
                            const size_t nl_int_21_1 = nl_span_length_20;
                            const _Bool nl_binary_21 = (_Bool)((uintmax_t)nl_int_21_0 < (uintmax_t)nl_int_21_1);
                            if (nl_binary_21) {
                                const nl_write_span_type_10 nl_actual_5_0 = nl_local_16;
                                const size_t nl_actual_5_1 = ((size_t)UINTMAX_C(0));
                                uint32_t *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
                                (void)nl_span_5;
                                const uint32_t nl_incoming_2 = ((uint32_t)UINTMAX_C(67));
                                *nl_span_5 = nl_incoming_2;
                            } else {
                            }
                        }
                    }
                    else { abort(); }
                    const nl_type_13 nl_loop_next_9_0 = nl_local_11;
                    const size_t nl_loop_next_9_1 = ((size_t)UINTMAX_C(0));
                    nl_loop_carry_42 = nl_loop_next_9_0;
                    nl_loop_carry_42_1 = nl_loop_next_9_1;
                    continue;
                } else {
                    const _Bool nl_binary_4 = ((size_t)UINTMAX_C(1)) < nl_local_12;
                    if (nl_binary_4) {
                        const nl_type_13 nl_loop_next_6_0 = nl_local_11;
                        const size_t nl_int_5_0 = nl_local_12;
                        const size_t nl_int_5_1 = ((size_t)UINTMAX_C(1));
                        const size_t nl_binary_5 = (size_t)((uintmax_t)nl_int_5_0 - (uintmax_t)nl_int_5_1);
                        const size_t nl_loop_next_6_1 = nl_binary_5;
                        nl_loop_carry_42 = nl_loop_next_6_0;
                        nl_loop_carry_42_1 = nl_loop_next_6_1;
                        continue;
                    } else {
                        nl_loop_value_42 = nl_local_11;
                        break;
                    }
                }
            }
            nl_type_13 nl_local_11 = nl_loop_value_42;
            (void)nl_local_11;
            uint32_t nl_loan_result_45;
            {
                const nl_type_13 *const nl_local_12 = &nl_local_11;
                (void)nl_local_12;
                const nl_heap_array *const nl_field_ref_48 = &(nl_local_12->f0);
                const nl_heap_array *const nl_actual_49_0 = nl_field_ref_48;
                const nl_read_span_type_10 nl_span_49 = { (uint32_t *)nl_actual_49_0->data, nl_actual_49_0->length };
                (void)nl_span_49;
                const nl_read_span_type_10 nl_local_13 = nl_span_49;
                (void)nl_local_13;
                const nl_heap_array *const nl_field_ref_53 = &(nl_local_12->f1);
                const nl_heap_array *const nl_actual_54_0 = nl_field_ref_53;
                const nl_read_span_type_10 nl_span_54 = { (uint32_t *)nl_actual_54_0->data, nl_actual_54_0->length };
                (void)nl_span_54;
                const nl_read_span_type_10 nl_local_14 = nl_span_54;
                (void)nl_local_14;
                const size_t nl_int_60_0 = ((size_t)UINTMAX_C(0));
                const nl_read_span_type_10 nl_actual_59_0 = nl_local_13;
                const size_t nl_span_length_59 = nl_actual_59_0.length;
                const size_t nl_int_60_1 = nl_span_length_59;
                const _Bool nl_binary_60 = (_Bool)((uintmax_t)nl_int_60_0 < (uintmax_t)nl_int_60_1);
                _Bool nl_if_value_4_61;
                if (nl_binary_60) {
                    const size_t nl_int_5_0 = ((size_t)UINTMAX_C(0));
                    const nl_read_span_type_10 nl_actual_4_0 = nl_local_14;
                    const size_t nl_span_length_4 = nl_actual_4_0.length;
                    const size_t nl_int_5_1 = nl_span_length_4;
                    const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
                    nl_if_value_4_61 = nl_binary_5;
                } else {
                    nl_if_value_4_61 = 0;
                }
                uint32_t nl_if_value_4_62;
                if (nl_if_value_4_61) {
                    const nl_read_span_type_10 nl_actual_4_0 = nl_local_13;
                    const size_t nl_actual_4_1 = ((size_t)UINTMAX_C(0));
                    const uint32_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
                    (void)nl_span_4;
                    const uint32_t nl_read_5 = *nl_span_4;
                    const uint32_t nl_local_15 = nl_read_5;
                    (void)nl_local_15;
                    const nl_read_span_type_10 nl_actual_10_0 = nl_local_14;
                    const size_t nl_actual_10_1 = ((size_t)UINTMAX_C(0));
                    const uint32_t *const nl_span_10 = nl_actual_10_0.data + nl_actual_10_1;
                    (void)nl_span_10;
                    const uint32_t nl_read_11 = *nl_span_10;
                    const uint32_t nl_local_16 = nl_read_11;
                    (void)nl_local_16;
                    const uint32_t nl_int_18_0 = nl_local_15;
                    const uint32_t *const nl_field_ref_16 = &(nl_local_12->f2);
                    const uint32_t nl_read_17 = *nl_field_ref_16;
                    const uint32_t nl_int_18_1 = nl_read_17;
                    const _Bool nl_binary_18 = (_Bool)((uintmax_t)nl_int_18_0 == (uintmax_t)nl_int_18_1);
                    uint32_t nl_if_value_5_19;
                    if (nl_binary_18) {
                        nl_if_value_5_19 = nl_local_16;
                    } else {
                        nl_if_value_5_19 = ((uint32_t)UINTMAX_C(9906));
                    }
                    nl_if_value_4_62 = nl_if_value_5_19;
                } else {
                    nl_if_value_4_62 = ((uint32_t)UINTMAX_C(9905));
                }
                nl_loan_result_45 = nl_if_value_4_62;
            }
            const uint32_t nl_local_15 = nl_loan_result_45;
            (void)nl_local_15;
            const nl_type_13 nl_pattern_66 = nl_local_11;
            const nl_heap_array nl_local_16 = nl_pattern_66.f0;
            (void)nl_local_16;
            const nl_heap_array nl_local_17 = nl_pattern_66.f1;
            (void)nl_local_17;
            const uint32_t nl_local_18 = nl_pattern_66.f2;
            (void)nl_local_18;
            nl_release_heap(nl_local_17);
            nl_release_heap(nl_local_16);
            nl_match_value_2_5 = nl_local_15;
            break;
        }
        default: abort();
        }
        nl_match_value_1_5 = nl_match_value_2_5;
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
