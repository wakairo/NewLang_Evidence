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
typedef struct { nl_heap_array f0; size_t f1; } nl_type_16;
_Static_assert(sizeof(nl_type_16) == 24 && _Alignof(nl_type_16) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_16, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_16, f1) == 16, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_heap_array some; }; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 24 && _Alignof(nl_type_11) == 8 && offsetof(nl_type_11, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_11, some) == 8 && sizeof(nl_heap_array) == 16 && _Alignof(nl_heap_array) == 8, "NewLang payload target layout");
typedef struct { uint8_t tag; union { size_t some; }; } nl_type_15;
_Static_assert(sizeof(nl_type_15) == 16 && _Alignof(nl_type_15) == 8 && offsetof(nl_type_15, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_15, some) == 8 && sizeof(size_t) == 8 && _Alignof(size_t) == 8, "NewLang payload target layout");
typedef struct { uint8_t elements[21]; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 21 && _Alignof(nl_type_12) == 1, "NewLang Array target layout");
typedef struct { uint8_t elements[3]; } nl_type_13;
_Static_assert(sizeof(nl_type_13) == 3 && _Alignof(nl_type_13) == 1, "NewLang Array target layout");
typedef struct { uint8_t elements[15]; } nl_type_14;
_Static_assert(sizeof(nl_type_14) == 15 && _Alignof(nl_type_14) == 1, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_6;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_6;
static size_t nl_fn_12(const nl_read_span_type_6 nl_local_15, const size_t nl_local_16, const uint8_t nl_local_17);
static _Bool nl_fn_16(nl_type_16 *const nl_local_21, const size_t nl_local_22);
static _Bool nl_fn_10(nl_type_16 *const nl_local_19, const nl_read_span_type_6 nl_local_20);
static nl_type_15 nl_fn_15(nl_type_16 *const nl_local_9, const nl_read_span_type_6 nl_local_10, const uint8_t nl_local_11, const nl_read_span_type_6 nl_local_12);
static _Bool nl_fn_13(const nl_type_16 *const nl_local_16, const nl_read_span_type_6 nl_local_17);
static void nl_fn_11(const nl_type_16 nl_local_20);
static void nl_fn_14(void);

static size_t nl_fn_12(const nl_read_span_type_6 nl_local_15, const size_t nl_local_16, const uint8_t nl_local_17)
{
    (void)nl_local_15;
    (void)nl_local_16;
    (void)nl_local_17;
    size_t nl_loop_value_3;
    size_t nl_loop_carry_3 = nl_local_16;
    for (;;) {
        const size_t nl_local_18 = nl_loop_carry_3;
        (void)nl_local_18;
        const size_t nl_int_5_0 = nl_local_18;
        const nl_read_span_type_6 nl_actual_4_0 = nl_local_15;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
        if (nl_binary_5) {
            const nl_read_span_type_6 nl_actual_4_0 = nl_local_15;
            const size_t nl_actual_4_1 = nl_local_18;
            const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
            (void)nl_span_4;
            const uint8_t nl_read_5 = *nl_span_4;
            const uint8_t nl_int_7_0 = nl_read_5;
            const uint8_t nl_int_7_1 = nl_local_17;
            const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 == (uintmax_t)nl_int_7_1);
            if (nl_binary_7) {
                nl_loop_value_3 = nl_local_18;
                break;
            } else {
                const size_t nl_int_4_0 = nl_local_18;
                const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                const size_t nl_loop_next_5_0 = nl_binary_4;
                nl_loop_carry_3 = nl_loop_next_5_0;
                continue;
            }
        } else {
            const nl_read_span_type_6 nl_actual_3_0 = nl_local_15;
            const size_t nl_span_length_3 = nl_actual_3_0.length;
            nl_loop_value_3 = nl_span_length_3;
            break;
        }
    }
    return nl_loop_value_3;
}

static _Bool nl_fn_16(nl_type_16 *const nl_local_21, const size_t nl_local_22)
{
    (void)nl_local_21;
    (void)nl_local_22;
    nl_heap_array *const nl_field_ref_3 = &(nl_local_21->f0);
    nl_heap_array *const nl_actual_4_0 = nl_field_ref_3;
    const nl_write_span_type_6 nl_span_4 = { (uint8_t *)nl_actual_4_0->data, nl_actual_4_0->length };
    (void)nl_span_4;
    const nl_write_span_type_6 nl_actual_5_0 = nl_span_4;
    const size_t nl_span_length_5 = nl_actual_5_0.length;
    const size_t nl_local_23 = nl_span_length_5;
    (void)nl_local_23;
    size_t *const nl_field_ref_9 = &(nl_local_21->f1);
    const size_t nl_read_10 = *nl_field_ref_9;
    const size_t nl_local_24 = nl_read_10;
    (void)nl_local_24;
    const _Bool nl_binary_15 = nl_local_24 <= nl_local_23;
    _Bool nl_if_value_1_16;
    if (nl_binary_15) {
        const size_t nl_int_6_0 = nl_local_22;
        const size_t nl_int_5_0 = nl_local_23;
        const size_t nl_int_5_1 = nl_local_24;
        const size_t nl_binary_5 = (size_t)((uintmax_t)nl_int_5_0 - (uintmax_t)nl_int_5_1);
        const size_t nl_int_6_1 = nl_binary_5;
        const _Bool nl_binary_6 = (_Bool)((uintmax_t)nl_int_6_0 <= (uintmax_t)nl_int_6_1);
        nl_if_value_1_16 = nl_binary_6;
    } else {
        nl_if_value_1_16 = 0;
    }
    if (nl_if_value_1_16) {
        return ((_Bool)1);
    } else {
    }
    const _Bool nl_binary_22 = nl_local_24 > ((size_t)UINTMAX_C(1000000));
    _Bool nl_if_value_1_23;
    if (nl_binary_22) {
        nl_if_value_1_23 = 1;
    } else {
        const _Bool nl_binary_4 = nl_local_22 > ((size_t)UINTMAX_C(1000000));
        nl_if_value_1_23 = nl_binary_4;
    }
    if (nl_if_value_1_23) {
        return ((_Bool)0);
    } else {
    }
    size_t nl_block_result_27;
    {
        const size_t nl_int_30_0 = nl_local_24;
        const size_t nl_int_30_1 = nl_local_22;
        const size_t nl_binary_30 = (size_t)((uintmax_t)nl_int_30_0 + (uintmax_t)nl_int_30_1);
        nl_block_result_27 = nl_binary_30;
    }
    const size_t nl_int_32_0 = nl_block_result_27;
    const size_t nl_int_32_1 = ((size_t)UINTMAX_C(2));
    const size_t nl_binary_32 = (size_t)((uintmax_t)nl_int_32_0 * (uintmax_t)nl_int_32_1);
    nl_type_11 nl_result_33 = {.tag = 1};
    if (nl_try_heap_array(&nl_result_33.some, nl_binary_32, sizeof(uint8_t)))
        nl_result_33.tag = 2;
    const nl_type_11 nl_matched_1_34 = nl_result_33;
    _Bool nl_match_value_1_34;
    switch (nl_matched_1_34.tag) {
    case 1: {
        nl_match_value_1_34 = ((_Bool)0);
        break;
    }
    case 2: {
        nl_heap_array nl_local_25 = nl_matched_1_34.some;
        (void)nl_local_25;
        _Bool nl_loan_result_2;
        {
            nl_heap_array *const nl_local_26 = &nl_local_25;
            (void)nl_local_26;
            nl_heap_array *const nl_actual_5_0 = nl_local_26;
            const nl_write_span_type_6 nl_span_5 = { (uint8_t *)nl_actual_5_0->data, nl_actual_5_0->length };
            (void)nl_span_5;
            const nl_write_span_type_6 nl_local_27 = nl_span_5;
            (void)nl_local_27;
            nl_heap_array *const nl_field_ref_9 = &(nl_local_21->f0);
            nl_heap_array *const nl_actual_10_0 = nl_field_ref_9;
            const nl_write_span_type_6 nl_span_10 = { (uint8_t *)nl_actual_10_0->data, nl_actual_10_0->length };
            (void)nl_span_10;
            const nl_write_span_type_6 nl_local_28 = nl_span_10;
            (void)nl_local_28;
            const size_t nl_int_16_0 = nl_local_24;
            const nl_write_span_type_6 nl_actual_15_0 = nl_local_28;
            const size_t nl_span_length_15 = nl_actual_15_0.length;
            const size_t nl_int_16_1 = nl_span_length_15;
            const _Bool nl_binary_16 = (_Bool)((uintmax_t)nl_int_16_0 <= (uintmax_t)nl_int_16_1);
            _Bool nl_if_value_3_17;
            if (nl_binary_16) {
                const size_t nl_int_5_0 = nl_local_24;
                const nl_write_span_type_6 nl_actual_4_0 = nl_local_27;
                const size_t nl_span_length_4 = nl_actual_4_0.length;
                const size_t nl_int_5_1 = nl_span_length_4;
                const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 <= (uintmax_t)nl_int_5_1);
                nl_if_value_3_17 = nl_binary_5;
            } else {
                nl_if_value_3_17 = 0;
            }
            _Bool nl_if_value_3_18;
            if (nl_if_value_3_17) {
                const nl_write_span_type_6 nl_actual_5_0 = nl_local_27;
                const size_t nl_actual_5_1 = ((size_t)UINTMAX_C(0));
                const size_t nl_actual_5_2 = nl_local_24;
                const nl_write_span_type_6 nl_span_5 = { nl_actual_5_2 ? nl_actual_5_0.data + nl_actual_5_1 : NULL, nl_actual_5_2 };
                (void)nl_span_5;
                const nl_write_span_type_6 nl_actual_10_0 = nl_span_5;
                const nl_write_span_type_6 nl_actual_9_0 = nl_local_28;
                const size_t nl_actual_9_1 = ((size_t)UINTMAX_C(0));
                const size_t nl_actual_9_2 = nl_local_24;
                const nl_write_span_type_6 nl_span_9 = { nl_actual_9_2 ? nl_actual_9_0.data + nl_actual_9_1 : NULL, nl_actual_9_2 };
                (void)nl_span_9;
                const nl_write_span_type_6 nl_actual_10_1 = nl_span_9;
                if (nl_actual_10_0.length)
                    memmove(nl_actual_10_0.data, nl_actual_10_1.data, nl_actual_10_0.length * sizeof(*nl_actual_10_0.data));
                nl_if_value_3_18 = ((_Bool)1);
            } else {
                nl_if_value_3_18 = ((_Bool)0);
            }
            nl_loan_result_2 = nl_if_value_3_18;
        }
        const _Bool nl_local_29 = nl_loan_result_2;
        (void)nl_local_29;
        _Bool nl_if_value_2_22;
        if (nl_local_29) {
            nl_heap_array *const nl_field_ref_4 = &(nl_local_21->f0);
            const nl_heap_array nl_incoming_2 = nl_local_25;
            const nl_heap_array nl_replace_old_2 = *nl_field_ref_4;
            *nl_field_ref_4 = nl_incoming_2;
            nl_release_heap(nl_replace_old_2);
            nl_if_value_2_22 = ((_Bool)1);
        } else {
            nl_release_heap(nl_local_25);
            nl_if_value_2_22 = ((_Bool)0);
        }
        nl_match_value_1_34 = nl_if_value_2_22;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_34;
}

static _Bool nl_fn_10(nl_type_16 *const nl_local_19, const nl_read_span_type_6 nl_local_20)
{
    (void)nl_local_19;
    (void)nl_local_20;
    nl_type_16 *const nl_actual_2_0 = nl_local_19;
    const nl_read_span_type_6 nl_actual_5_0 = nl_local_20;
    const size_t nl_span_length_5 = nl_actual_5_0.length;
    const size_t nl_actual_2_1 = nl_span_length_5;
    const _Bool nl_call_2 = nl_fn_16(nl_actual_2_0, nl_actual_2_1);
    const _Bool nl_binary_6 = !nl_call_2;
    if (nl_binary_6) {
        return ((_Bool)0);
    } else {
    }
    nl_heap_array *const nl_field_ref_11 = &(nl_local_19->f0);
    nl_heap_array *const nl_actual_12_0 = nl_field_ref_11;
    const nl_write_span_type_6 nl_span_12 = { (uint8_t *)nl_actual_12_0->data, nl_actual_12_0->length };
    (void)nl_span_12;
    const nl_write_span_type_6 nl_local_25 = nl_span_12;
    (void)nl_local_25;
    size_t *const nl_field_ref_16 = &(nl_local_19->f1);
    const size_t nl_read_17 = *nl_field_ref_16;
    const size_t nl_local_26 = nl_read_17;
    (void)nl_local_26;
    const size_t nl_int_23_0 = nl_local_26;
    const nl_write_span_type_6 nl_actual_22_0 = nl_local_25;
    const size_t nl_span_length_22 = nl_actual_22_0.length;
    const size_t nl_int_23_1 = nl_span_length_22;
    const _Bool nl_binary_23 = (_Bool)((uintmax_t)nl_int_23_0 <= (uintmax_t)nl_int_23_1);
    _Bool nl_if_value_1_24;
    if (nl_binary_23) {
        const nl_read_span_type_6 nl_actual_3_0 = nl_local_20;
        const size_t nl_span_length_3 = nl_actual_3_0.length;
        const size_t nl_int_8_0 = nl_span_length_3;
        const nl_write_span_type_6 nl_actual_5_0 = nl_local_25;
        const size_t nl_span_length_5 = nl_actual_5_0.length;
        const size_t nl_int_7_0 = nl_span_length_5;
        const size_t nl_int_7_1 = nl_local_26;
        const size_t nl_binary_7 = (size_t)((uintmax_t)nl_int_7_0 - (uintmax_t)nl_int_7_1);
        const size_t nl_int_8_1 = nl_binary_7;
        const _Bool nl_binary_8 = (_Bool)((uintmax_t)nl_int_8_0 <= (uintmax_t)nl_int_8_1);
        nl_if_value_1_24 = nl_binary_8;
    } else {
        nl_if_value_1_24 = 0;
    }
    _Bool nl_if_value_1_25;
    if (nl_if_value_1_24) {
        const nl_write_span_type_6 nl_actual_6_0 = nl_local_25;
        const size_t nl_actual_6_1 = nl_local_26;
        const nl_read_span_type_6 nl_actual_5_0 = nl_local_20;
        const size_t nl_span_length_5 = nl_actual_5_0.length;
        const size_t nl_actual_6_2 = nl_span_length_5;
        const nl_write_span_type_6 nl_span_6 = { nl_actual_6_2 ? nl_actual_6_0.data + nl_actual_6_1 : NULL, nl_actual_6_2 };
        (void)nl_span_6;
        const nl_write_span_type_6 nl_actual_8_0 = nl_span_6;
        const nl_read_span_type_6 nl_actual_8_1 = nl_local_20;
        if (nl_actual_8_0.length)
            memmove(nl_actual_8_0.data, nl_actual_8_1.data, nl_actual_8_0.length * sizeof(*nl_actual_8_0.data));
        size_t *const nl_field_ref_12 = &(nl_local_19->f1);
        const size_t nl_int_16_0 = nl_local_26;
        const nl_read_span_type_6 nl_actual_15_0 = nl_local_20;
        const size_t nl_span_length_15 = nl_actual_15_0.length;
        const size_t nl_int_16_1 = nl_span_length_15;
        const size_t nl_binary_16 = (size_t)((uintmax_t)nl_int_16_0 + (uintmax_t)nl_int_16_1);
        const size_t nl_incoming_10 = nl_binary_16;
        *nl_field_ref_12 = nl_incoming_10;
        nl_if_value_1_25 = ((_Bool)1);
    } else {
        nl_if_value_1_25 = ((_Bool)0);
    }
    return nl_if_value_1_25;
}

static nl_type_15 nl_fn_15(nl_type_16 *const nl_local_9, const nl_read_span_type_6 nl_local_10, const uint8_t nl_local_11, const nl_read_span_type_6 nl_local_12)
{
    (void)nl_local_9;
    (void)nl_local_10;
    (void)nl_local_11;
    (void)nl_local_12;
    nl_type_15 nl_loop_value_4;
    size_t nl_loop_carry_4 = ((size_t)UINTMAX_C(0));
    size_t nl_loop_carry_4_1 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_13 = nl_loop_carry_4;
        (void)nl_local_13;
        const size_t nl_local_14 = nl_loop_carry_4_1;
        (void)nl_local_14;
        const nl_read_span_type_6 nl_actual_2_0 = nl_local_10;
        const size_t nl_actual_2_1 = nl_local_13;
        const uint8_t nl_actual_2_2 = nl_local_11;
        const size_t nl_call_2 = nl_fn_12(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2);
        const size_t nl_local_18 = nl_call_2;
        (void)nl_local_18;
        const _Bool nl_binary_10 = nl_local_13 > nl_local_18;
        _Bool nl_if_value_2_11;
        if (nl_binary_10) {
            nl_if_value_2_11 = 1;
        } else {
            const size_t nl_int_5_0 = nl_local_18;
            const nl_read_span_type_6 nl_actual_4_0 = nl_local_10;
            const size_t nl_span_length_4 = nl_actual_4_0.length;
            const size_t nl_int_5_1 = nl_span_length_4;
            const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 > (uintmax_t)nl_int_5_1);
            nl_if_value_2_11 = nl_binary_5;
        }
        if (nl_if_value_2_11) {
            nl_type_15 nl_result_2 = {.tag = 1};
            nl_loop_value_4 = nl_result_2;
            break;
        } else {
        }
        const _Bool nl_binary_17 = nl_local_14 == ((size_t)UINTMAX_C(0));
        _Bool nl_if_value_2_18;
        if (nl_binary_17) {
            nl_if_value_2_18 = 1;
        } else {
            nl_type_16 *const nl_actual_2_0 = nl_local_9;
            const nl_read_span_type_6 nl_actual_2_1 = nl_local_12;
            const _Bool nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1);
            nl_if_value_2_18 = nl_call_2;
        }
        const _Bool nl_local_19 = nl_if_value_2_18;
        (void)nl_local_19;
        const _Bool nl_binary_22 = !nl_local_19;
        _Bool nl_if_value_2_23;
        if (nl_binary_22) {
            nl_if_value_2_23 = 1;
        } else {
            nl_type_16 *const nl_actual_2_0 = nl_local_9;
            const nl_read_span_type_6 nl_actual_9_0 = nl_local_10;
            const size_t nl_actual_9_1 = nl_local_13;
            const size_t nl_int_8_0 = nl_local_18;
            const size_t nl_int_8_1 = nl_local_13;
            const size_t nl_binary_8 = (size_t)((uintmax_t)nl_int_8_0 - (uintmax_t)nl_int_8_1);
            const size_t nl_actual_9_2 = nl_binary_8;
            const nl_read_span_type_6 nl_span_9 = { nl_actual_9_2 ? nl_actual_9_0.data + nl_actual_9_1 : NULL, nl_actual_9_2 };
            (void)nl_span_9;
            const nl_read_span_type_6 nl_actual_2_1 = nl_span_9;
            const _Bool nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1);
            const _Bool nl_binary_10 = !nl_call_2;
            nl_if_value_2_23 = nl_binary_10;
        }
        if (nl_if_value_2_23) {
            nl_type_15 nl_result_2 = {.tag = 1};
            nl_loop_value_4 = nl_result_2;
            break;
        } else {
        }
        const _Bool nl_binary_29 = nl_local_14 == ((size_t)UINTMAX_C(18446744073709551615));
        if (nl_binary_29) {
            nl_type_15 nl_result_2 = {.tag = 1};
            nl_loop_value_4 = nl_result_2;
            break;
        } else {
        }
        const size_t nl_int_36_0 = nl_local_18;
        const nl_read_span_type_6 nl_actual_35_0 = nl_local_10;
        const size_t nl_span_length_35 = nl_actual_35_0.length;
        const size_t nl_int_36_1 = nl_span_length_35;
        const _Bool nl_binary_36 = (_Bool)((uintmax_t)nl_int_36_0 == (uintmax_t)nl_int_36_1);
        if (nl_binary_36) {
            const size_t nl_int_4_0 = nl_local_14;
            const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
            nl_type_15 nl_result_5 = {.tag = 2, .some = nl_binary_4};
            nl_loop_value_4 = nl_result_5;
            break;
        } else {
            const size_t nl_int_4_0 = nl_local_18;
            const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
            const size_t nl_loop_next_8_0 = nl_binary_4;
            const size_t nl_int_7_0 = nl_local_14;
            const size_t nl_int_7_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_7 = (size_t)((uintmax_t)nl_int_7_0 + (uintmax_t)nl_int_7_1);
            const size_t nl_loop_next_8_1 = nl_binary_7;
            nl_loop_carry_4 = nl_loop_next_8_0;
            nl_loop_carry_4_1 = nl_loop_next_8_1;
            continue;
        }
    }
    return nl_loop_value_4;
}

static _Bool nl_fn_13(const nl_type_16 *const nl_local_16, const nl_read_span_type_6 nl_local_17)
{
    (void)nl_local_16;
    (void)nl_local_17;
    const nl_heap_array *const nl_field_ref_3 = &(nl_local_16->f0);
    const nl_heap_array *const nl_actual_4_0 = nl_field_ref_3;
    const nl_read_span_type_6 nl_span_4 = { (uint8_t *)nl_actual_4_0->data, nl_actual_4_0->length };
    (void)nl_span_4;
    const nl_read_span_type_6 nl_local_18 = nl_span_4;
    (void)nl_local_18;
    const size_t *const nl_field_ref_8 = &(nl_local_16->f1);
    const size_t nl_read_9 = *nl_field_ref_8;
    const size_t nl_int_12_0 = nl_read_9;
    const nl_read_span_type_6 nl_actual_11_0 = nl_local_17;
    const size_t nl_span_length_11 = nl_actual_11_0.length;
    const size_t nl_int_12_1 = nl_span_length_11;
    const _Bool nl_binary_12 = (_Bool)((uintmax_t)nl_int_12_0 != (uintmax_t)nl_int_12_1);
    _Bool nl_if_value_1_13;
    if (nl_binary_12) {
        nl_if_value_1_13 = 1;
    } else {
        const nl_read_span_type_6 nl_actual_3_0 = nl_local_17;
        const size_t nl_span_length_3 = nl_actual_3_0.length;
        const size_t nl_int_6_0 = nl_span_length_3;
        const nl_read_span_type_6 nl_actual_5_0 = nl_local_18;
        const size_t nl_span_length_5 = nl_actual_5_0.length;
        const size_t nl_int_6_1 = nl_span_length_5;
        const _Bool nl_binary_6 = (_Bool)((uintmax_t)nl_int_6_0 > (uintmax_t)nl_int_6_1);
        nl_if_value_1_13 = nl_binary_6;
    }
    if (nl_if_value_1_13) {
        return ((_Bool)0);
    } else {
    }
    _Bool nl_loop_value_18;
    size_t nl_loop_carry_18 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_19 = nl_loop_carry_18;
        (void)nl_local_19;
        const size_t nl_int_5_0 = nl_local_19;
        const nl_read_span_type_6 nl_actual_4_0 = nl_local_17;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
        if (nl_binary_5) {
            const nl_read_span_type_6 nl_actual_4_0 = nl_local_18;
            const size_t nl_actual_4_1 = nl_local_19;
            const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
            (void)nl_span_4;
            const uint8_t nl_read_5 = *nl_span_4;
            const uint8_t nl_int_10_0 = nl_read_5;
            const nl_read_span_type_6 nl_actual_8_0 = nl_local_17;
            const size_t nl_actual_8_1 = nl_local_19;
            const uint8_t *const nl_span_8 = nl_actual_8_0.data + nl_actual_8_1;
            (void)nl_span_8;
            const uint8_t nl_read_9 = *nl_span_8;
            const uint8_t nl_int_10_1 = nl_read_9;
            const _Bool nl_binary_10 = (_Bool)((uintmax_t)nl_int_10_0 == (uintmax_t)nl_int_10_1);
            if (nl_binary_10) {
                const size_t nl_int_4_0 = nl_local_19;
                const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                const size_t nl_loop_next_5_0 = nl_binary_4;
                nl_loop_carry_18 = nl_loop_next_5_0;
                continue;
            } else {
                nl_loop_value_18 = ((_Bool)0);
                break;
            }
        } else {
            nl_loop_value_18 = ((_Bool)1);
            break;
        }
    }
    return nl_loop_value_18;
}

static void nl_fn_11(const nl_type_16 nl_local_20)
{
    (void)nl_local_20;
    const nl_type_16 nl_pattern_3 = nl_local_20;
    const nl_heap_array nl_local_21 = nl_pattern_3.f0;
    (void)nl_local_21;
    const size_t nl_local_22 = nl_pattern_3.f1;
    (void)nl_local_22;
    nl_release_heap(nl_local_21);
    return;
}

static void nl_fn_14(void)
{
    const uint8_t nl_element_3 = 114;
    const uint8_t nl_element_4 = 101;
    const uint8_t nl_element_5 = 100;
    const uint8_t nl_element_6 = 44;
    const uint8_t nl_element_7 = 103;
    const uint8_t nl_element_8 = 114;
    const uint8_t nl_element_9 = 101;
    const uint8_t nl_element_10 = 101;
    const uint8_t nl_element_11 = 110;
    const uint8_t nl_element_12 = 44;
    const uint8_t nl_element_13 = 44;
    const uint8_t nl_element_14 = 98;
    const uint8_t nl_element_15 = 108;
    const uint8_t nl_element_16 = 117;
    const uint8_t nl_element_17 = 101;
    const nl_type_14 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, nl_element_6, nl_element_7, nl_element_8, nl_element_9, nl_element_10, nl_element_11, nl_element_12, nl_element_13, nl_element_14, nl_element_15, nl_element_16, nl_element_17, } };
    const nl_type_14 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const uint8_t nl_element_21 = 32;
    const uint8_t nl_element_22 = 124;
    const uint8_t nl_element_23 = 32;
    const nl_type_13 nl_array_20 = { .elements = { nl_element_21, nl_element_22, nl_element_23, } };
    const nl_type_13 nl_local_2 = nl_array_20;
    (void)nl_local_2;
    const uint8_t nl_element_27 = 114;
    const uint8_t nl_element_28 = 101;
    const uint8_t nl_element_29 = 100;
    const uint8_t nl_element_30 = 32;
    const uint8_t nl_element_31 = 124;
    const uint8_t nl_element_32 = 32;
    const uint8_t nl_element_33 = 103;
    const uint8_t nl_element_34 = 114;
    const uint8_t nl_element_35 = 101;
    const uint8_t nl_element_36 = 101;
    const uint8_t nl_element_37 = 110;
    const uint8_t nl_element_38 = 32;
    const uint8_t nl_element_39 = 124;
    const uint8_t nl_element_40 = 32;
    const uint8_t nl_element_41 = 32;
    const uint8_t nl_element_42 = 124;
    const uint8_t nl_element_43 = 32;
    const uint8_t nl_element_44 = 98;
    const uint8_t nl_element_45 = 108;
    const uint8_t nl_element_46 = 117;
    const uint8_t nl_element_47 = 101;
    const nl_type_12 nl_array_26 = { .elements = { nl_element_27, nl_element_28, nl_element_29, nl_element_30, nl_element_31, nl_element_32, nl_element_33, nl_element_34, nl_element_35, nl_element_36, nl_element_37, nl_element_38, nl_element_39, nl_element_40, nl_element_41, nl_element_42, nl_element_43, nl_element_44, nl_element_45, nl_element_46, nl_element_47, } };
    const nl_type_12 nl_local_3 = nl_array_26;
    (void)nl_local_3;
    nl_type_11 nl_result_51 = {.tag = 1};
    if (nl_try_heap_array(&nl_result_51.some, ((size_t)UINTMAX_C(4)), sizeof(uint8_t)))
        nl_result_51.tag = 2;
    const nl_type_11 nl_matched_1_52 = nl_result_51;
    switch (nl_matched_1_52.tag) {
    case 1: {
        break;
    }
    case 2: {
        const nl_heap_array nl_local_4 = nl_matched_1_52.some;
        (void)nl_local_4;
        const nl_heap_array nl_member_4 = nl_local_4;
        const size_t nl_member_6 = ((size_t)UINTMAX_C(0));
        const nl_type_16 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
        nl_type_16 nl_local_5 = nl_product_2;
        (void)nl_local_5;
        nl_type_15 nl_loan_result_9;
        {
            nl_type_16 *const nl_local_6 = &nl_local_5;
            (void)nl_local_6;
            nl_type_15 nl_loan_result_11;
            {
                const nl_type_14 *const nl_local_7 = &nl_local_1;
                (void)nl_local_7;
                nl_type_15 nl_loan_result_13;
                {
                    const nl_type_13 *const nl_local_8 = &nl_local_2;
                    (void)nl_local_8;
                    nl_type_16 *const nl_actual_15_0 = nl_local_6;
                    const nl_type_14 *const nl_actual_18_0 = nl_local_7;
                    const nl_read_span_type_6 nl_span_18 = { nl_actual_18_0->elements, 15 };
                    (void)nl_span_18;
                    const nl_read_span_type_6 nl_actual_15_1 = nl_span_18;
                    const uint8_t nl_actual_15_2 = 44;
                    const nl_type_13 *const nl_actual_21_0 = nl_local_8;
                    const nl_read_span_type_6 nl_span_21 = { nl_actual_21_0->elements, 3 };
                    (void)nl_span_21;
                    const nl_read_span_type_6 nl_actual_15_3 = nl_span_21;
                    const nl_type_15 nl_call_15 = nl_fn_15(nl_actual_15_0, nl_actual_15_1, nl_actual_15_2, nl_actual_15_3);
                    nl_loan_result_13 = nl_call_15;
                }
                nl_loan_result_11 = nl_loan_result_13;
            }
            nl_loan_result_9 = nl_loan_result_11;
        }
        const nl_type_15 nl_local_13 = nl_loan_result_9;
        (void)nl_local_13;
        _Bool nl_loan_result_24;
        {
            const nl_type_16 *const nl_local_14 = &nl_local_5;
            (void)nl_local_14;
            _Bool nl_loan_result_26;
            {
                const nl_type_12 *const nl_local_15 = &nl_local_3;
                (void)nl_local_15;
                const nl_type_16 *const nl_actual_28_0 = nl_local_14;
                const nl_type_12 *const nl_actual_31_0 = nl_local_15;
                const nl_read_span_type_6 nl_span_31 = { nl_actual_31_0->elements, 21 };
                (void)nl_span_31;
                const nl_read_span_type_6 nl_actual_28_1 = nl_span_31;
                const _Bool nl_call_28 = nl_fn_13(nl_actual_28_0, nl_actual_28_1);
                nl_loan_result_26 = nl_call_28;
            }
            nl_loan_result_24 = nl_loan_result_26;
        }
        const _Bool nl_local_19 = nl_loan_result_24;
        (void)nl_local_19;
        const nl_type_16 nl_actual_34_0 = nl_local_5;
        nl_fn_11(nl_actual_34_0);
        const nl_type_15 nl_matched_2_38 = nl_local_13;
        switch (nl_matched_2_38.tag) {
        case 1: {
            if (!(((_Bool)0))) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            break;
        }
        case 2: {
            const size_t nl_local_23 = nl_matched_2_38.some;
            (void)nl_local_23;
            const _Bool nl_binary_4 = nl_local_23 == ((size_t)UINTMAX_C(4));
            if (!(nl_binary_4)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            break;
        }
        default: abort();
        }
        if (!(nl_local_19)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        break;
    }
    default: abort();
    }
    return;
}

int main(void)
{
    nl_fn_14();
    return 0;
}
