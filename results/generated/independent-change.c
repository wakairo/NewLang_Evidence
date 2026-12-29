#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
_Static_assert(PTRDIFF_MAX == INTMAX_C(9223372036854775807), "NewLang range size mismatch");
typedef struct { uintptr_t f0, f1; } nl_grant_bundle;
/* Preserve actual allocator outcomes through host optimization. */
static void *(*volatile nl_allocate_one)(size_t) = malloc;
static void (*volatile nl_release_one)(void *) = free;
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
typedef struct { uint8_t f0; } nl_type_14;
_Static_assert(sizeof(nl_type_14) == 1 && _Alignof(nl_type_14) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_14, f0) == 0, "NewLang nominal field layout");
typedef struct { uint64_t f0; } nl_type_15;
_Static_assert(sizeof(nl_type_15) == 8 && _Alignof(nl_type_15) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_15, f0) == 0, "NewLang nominal field layout");
typedef struct { size_t f0; } nl_type_16;
_Static_assert(sizeof(nl_type_16) == 8 && _Alignof(nl_type_16) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_16, f0) == 0, "NewLang nominal field layout");
typedef struct { uintptr_t f0; uint8_t f1; uintptr_t f2; uint8_t f3; } nl_type_18;
_Static_assert(sizeof(nl_type_18) == 32 && _Alignof(nl_type_18) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_18, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_18, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_18, f2) == 16, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_18, f3) == 24, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_heap_array variant_1; }; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 24 && _Alignof(nl_type_11) == 8 && offsetof(nl_type_11, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_11, variant_1) == 8 && sizeof(nl_heap_array) == 16 && _Alignof(nl_heap_array) == 8, "NewLang payload target layout");
typedef struct { uint8_t tag; union { nl_heap_array some; }; } nl_type_13;
_Static_assert(sizeof(nl_type_13) == 24 && _Alignof(nl_type_13) == 8 && offsetof(nl_type_13, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_13, some) == 8 && sizeof(nl_heap_array) == 16 && _Alignof(nl_heap_array) == 8, "NewLang payload target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_6;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_6;
static nl_type_11 nl_fn_10(const nl_heap_array nl_local_32, const _Bool nl_local_33, nl_type_16 *const nl_local_34);
static nl_type_11 nl_fn_14(const nl_heap_array nl_local_29, const _Bool nl_local_30, nl_type_16 *const nl_local_31);
static uint8_t nl_fn_12(const _Bool nl_local_22);
static size_t nl_fn_11(const _Bool nl_local_1, const _Bool nl_local_2);
static void nl_fn_13(void);

static nl_type_11 nl_fn_10(const nl_heap_array nl_local_32, const _Bool nl_local_33, nl_type_16 *const nl_local_34)
{
    (void)nl_local_32;
    (void)nl_local_33;
    (void)nl_local_34;
    size_t *const nl_field_ref_4 = &(nl_local_34->f0);
    const size_t nl_incoming_2 = ((size_t)UINTMAX_C(18446744073709551615));
    *nl_field_ref_4 = nl_incoming_2;
    nl_type_13 nl_result_8 = {.tag = 1};
    if (nl_try_heap_array(&nl_result_8.some, ((size_t)UINTMAX_C(2)), sizeof(uint8_t)))
        nl_result_8.tag = 2;
    const nl_type_13 nl_matched_1_9 = nl_result_8;
    nl_type_11 nl_match_value_1_9;
    switch (nl_matched_1_9.tag) {
    case 1: {
        nl_release_heap(nl_local_32);
        nl_type_11 nl_result_5 = {.tag = 2};
        nl_match_value_1_9 = nl_result_5;
        break;
    }
    case 2: {
        const nl_heap_array nl_local_35 = nl_matched_1_9.some;
        (void)nl_local_35;
        nl_type_11 nl_if_value_2_3;
        if (nl_local_33) {
            nl_release_heap(nl_local_32);
            nl_type_11 nl_result_6 = {.tag = 1, .variant_1 = nl_local_35};
            nl_if_value_2_3 = nl_result_6;
        } else {
            nl_release_heap(nl_local_35);
            nl_type_11 nl_result_6 = {.tag = 1, .variant_1 = nl_local_32};
            nl_if_value_2_3 = nl_result_6;
        }
        nl_match_value_1_9 = nl_if_value_2_3;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_9;
}

static nl_type_11 nl_fn_14(const nl_heap_array nl_local_29, const _Bool nl_local_30, nl_type_16 *const nl_local_31)
{
    (void)nl_local_29;
    (void)nl_local_30;
    (void)nl_local_31;
    const nl_heap_array nl_actual_2_0 = nl_local_29;
    const _Bool nl_actual_2_1 = nl_local_30;
    nl_type_16 *const nl_actual_2_2 = nl_local_31;
    const nl_type_11 nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2);
    return nl_call_2;
}

static uint8_t nl_fn_12(const _Bool nl_local_22)
{
    (void)nl_local_22;
    nl_type_13 nl_result_3 = {.tag = 1};
    if (nl_try_heap_array(&nl_result_3.some, ((size_t)UINTMAX_C(7)), sizeof(uint8_t)))
        nl_result_3.tag = 2;
    const nl_type_13 nl_matched_1_4 = nl_result_3;
    uint8_t nl_match_value_1_4;
    switch (nl_matched_1_4.tag) {
    case 1: {
        nl_match_value_1_4 = 0;
        break;
    }
    case 2: {
        nl_heap_array nl_local_23 = nl_matched_1_4.some;
        (void)nl_local_23;
        {
            nl_heap_array *const nl_local_24 = &nl_local_23;
            (void)nl_local_24;
            nl_heap_array *const nl_actual_6_0 = nl_local_24;
            const nl_write_span_type_6 nl_span_6 = { (uint8_t *)nl_actual_6_0->data, nl_actual_6_0->length };
            (void)nl_span_6;
            const nl_write_span_type_6 nl_actual_8_0 = nl_span_6;
            const size_t nl_actual_8_1 = ((size_t)UINTMAX_C(3));
            uint8_t *const nl_span_8 = nl_actual_8_0.data + nl_actual_8_1;
            (void)nl_span_8;
            const uint8_t nl_incoming_4 = 83;
            *nl_span_8 = nl_incoming_4;
        }
        size_t nl_loan_result_12;
        {
            const nl_heap_array *const nl_local_25 = &nl_local_23;
            (void)nl_local_25;
            const nl_heap_array *const nl_actual_15_0 = nl_local_25;
            const nl_read_span_type_6 nl_span_15 = { (uint8_t *)nl_actual_15_0->data, nl_actual_15_0->length };
            (void)nl_span_15;
            const nl_read_span_type_6 nl_actual_16_0 = nl_span_15;
            const size_t nl_span_length_16 = nl_actual_16_0.length;
            nl_loan_result_12 = nl_span_length_16;
        }
        const size_t nl_local_26 = nl_loan_result_12;
        (void)nl_local_26;
        const size_t nl_member_21 = ((size_t)UINTMAX_C(7));
        const nl_type_16 nl_product_19 = { .f0 = nl_member_21, };
        nl_type_16 nl_local_27 = nl_product_19;
        (void)nl_local_27;
        nl_type_11 nl_loan_result_24;
        {
            nl_type_16 *const nl_local_28 = &nl_local_27;
            (void)nl_local_28;
            const nl_heap_array nl_actual_26_0 = nl_local_23;
            const _Bool nl_actual_26_1 = nl_local_22;
            nl_type_16 *const nl_actual_26_2 = nl_local_28;
            const nl_type_11 nl_call_26 = nl_fn_14(nl_actual_26_0, nl_actual_26_1, nl_actual_26_2);
            nl_loan_result_24 = nl_call_26;
        }
        const nl_type_11 nl_local_35 = nl_loan_result_24;
        (void)nl_local_35;
        const size_t nl_local_36 = nl_local_27.f0;
        (void)nl_local_36;
        const _Bool nl_binary_37 = nl_local_36 == ((size_t)UINTMAX_C(18446744073709551615));
        if (!(nl_binary_37)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        const nl_type_11 nl_matched_2_41 = nl_local_35;
        uint8_t nl_match_value_2_41;
        switch (nl_matched_2_41.tag) {
        case 2: {
            nl_match_value_2_41 = 0;
            break;
        }
        case 1: {
            const nl_heap_array nl_local_37 = nl_matched_2_41.variant_1;
            (void)nl_local_37;
            size_t nl_loan_result_2;
            {
                const nl_heap_array *const nl_local_38 = &nl_local_37;
                (void)nl_local_38;
                const nl_heap_array *const nl_actual_5_0 = nl_local_38;
                const nl_read_span_type_6 nl_span_5 = { (uint8_t *)nl_actual_5_0->data, nl_actual_5_0->length };
                (void)nl_span_5;
                const nl_read_span_type_6 nl_actual_6_0 = nl_span_5;
                const size_t nl_span_length_6 = nl_actual_6_0.length;
                nl_loan_result_2 = nl_span_length_6;
            }
            const size_t nl_local_39 = nl_loan_result_2;
            (void)nl_local_39;
            uint8_t nl_loan_result_9;
            {
                const nl_heap_array *const nl_local_40 = &nl_local_37;
                (void)nl_local_40;
                const nl_heap_array *const nl_actual_12_0 = nl_local_40;
                const nl_read_span_type_6 nl_span_12 = { (uint8_t *)nl_actual_12_0->data, nl_actual_12_0->length };
                (void)nl_span_12;
                const nl_read_span_type_6 nl_local_41 = nl_span_12;
                (void)nl_local_41;
                const size_t nl_int_18_0 = ((size_t)UINTMAX_C(3));
                const nl_read_span_type_6 nl_actual_17_0 = nl_local_41;
                const size_t nl_span_length_17 = nl_actual_17_0.length;
                const size_t nl_int_18_1 = nl_span_length_17;
                const _Bool nl_binary_18 = (_Bool)((uintmax_t)nl_int_18_0 < (uintmax_t)nl_int_18_1);
                uint8_t nl_if_value_4_19;
                if (nl_binary_18) {
                    const nl_read_span_type_6 nl_actual_4_0 = nl_local_41;
                    const size_t nl_actual_4_1 = ((size_t)UINTMAX_C(3));
                    const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
                    (void)nl_span_4;
                    const uint8_t nl_read_5 = *nl_span_4;
                    nl_if_value_4_19 = nl_read_5;
                } else {
                    nl_if_value_4_19 = 59;
                }
                nl_loan_result_9 = nl_if_value_4_19;
            }
            const uint8_t nl_local_42 = nl_loan_result_9;
            (void)nl_local_42;
            if (nl_local_22) {
                const _Bool nl_binary_4 = nl_local_39 == ((size_t)UINTMAX_C(2));
                _Bool nl_if_value_4_5;
                if (nl_binary_4) {
                    const uint8_t nl_int_4_0 = nl_local_42;
                    const uint8_t nl_int_4_1 = 59;
                    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
                    nl_if_value_4_5 = nl_binary_4;
                } else {
                    nl_if_value_4_5 = 0;
                }
                if (!(nl_if_value_4_5)) {
                    fputs("NewLang: assertion failed\n", stderr);
                    abort();
                }
            } else {
                const _Bool nl_binary_4 = nl_local_39 == ((size_t)UINTMAX_C(7));
                _Bool nl_if_value_4_5;
                if (nl_binary_4) {
                    const uint8_t nl_int_4_0 = nl_local_42;
                    const uint8_t nl_int_4_1 = 83;
                    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
                    nl_if_value_4_5 = nl_binary_4;
                } else {
                    nl_if_value_4_5 = 0;
                }
                if (!(nl_if_value_4_5)) {
                    fputs("NewLang: assertion failed\n", stderr);
                    abort();
                }
            }
            nl_release_heap(nl_local_37);
            nl_match_value_2_41 = nl_local_42;
            break;
        }
        default: abort();
        }
        nl_match_value_1_4 = nl_match_value_2_41;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_4;
}

static size_t nl_fn_11(const _Bool nl_local_1, const _Bool nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    size_t nl_match_value_1_3;
    _Static_assert(sizeof(nl_type_14) == 1 && _Alignof(nl_type_14) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(nl_type_14));
    if (!nl_grant_3) {
        nl_match_value_1_3 = ((size_t)UINTMAX_C(0));
    } else {
        const nl_grant_bundle nl_local_3 = {nl_grant_3, nl_grant_3};
        (void)nl_local_3;
        const nl_grant_bundle nl_pattern_4 = nl_local_3;
        const uintptr_t nl_local_4 = nl_pattern_4.f0;
        (void)nl_local_4;
        const uintptr_t nl_local_5 = nl_pattern_4.f1;
        (void)nl_local_5;
        size_t nl_match_value_2_8;
        _Static_assert(sizeof(nl_type_15) == 8 && _Alignof(nl_type_15) == 8 && _Alignof(max_align_t) >= 8, "grant layout");
        const uintptr_t nl_grant_8 = (uintptr_t)nl_allocate_one(sizeof(nl_type_15));
        if (!nl_grant_8) {
            nl_release_one((void *)nl_local_4);
            nl_match_value_2_8 = ((size_t)UINTMAX_C(12));
        } else {
            const nl_grant_bundle nl_local_6 = {nl_grant_8, nl_grant_8};
            (void)nl_local_6;
            const nl_grant_bundle nl_pattern_4 = nl_local_6;
            const uintptr_t nl_local_7 = nl_pattern_4.f0;
            (void)nl_local_7;
            const uintptr_t nl_local_8 = nl_pattern_4.f1;
            (void)nl_local_8;
            {
                const uintptr_t *const nl_local_9 = &nl_local_8;
                (void)nl_local_9;
                const uintptr_t *const nl_actual_13_0 = nl_local_9;
                const size_t nl_actual_13_1 = ((size_t)UINTMAX_C(0));
                const uint8_t nl_actual_13_2 = (uint8_t)31;
                ((unsigned char *)*nl_actual_13_0)[nl_actual_13_1] = nl_actual_13_2;
            }
            const uintptr_t nl_local_10 = nl_local_5;
            (void)nl_local_10;
            const uint8_t nl_local_11 = 0;
            (void)nl_local_11;
            uintptr_t nl_loan_result_24;
            {
                const uint8_t nl_member_30 = 61;
                const nl_type_14 nl_product_28 = { .f0 = nl_member_30, };
                *(nl_type_14 *)nl_local_10 = nl_product_28;
                nl_loan_result_24 = nl_local_10;
            }
            const uintptr_t nl_local_13 = nl_loan_result_24;
            (void)nl_local_13;
            const uintptr_t nl_member_36 = nl_local_13;
            const uint8_t nl_member_38 = nl_local_11;
            const uintptr_t nl_member_40 = nl_local_4;
            const uint8_t nl_member_42 = 1;
            const nl_type_18 nl_product_34 = { .f0 = nl_member_36, .f1 = nl_member_38, .f2 = nl_member_40, .f3 = nl_member_42, };
            const nl_type_18 nl_local_14 = nl_product_34;
            (void)nl_local_14;
            nl_type_18 nl_loop_value_48;
            size_t nl_loop_carry_48 = ((size_t)UINTMAX_C(0));
            nl_type_18 nl_loop_carry_48_1 = nl_local_14;
            uint8_t nl_loop_carry_48_2 = 1;
            for (;;) {
                const size_t nl_local_15 = nl_loop_carry_48;
                (void)nl_local_15;
                const nl_type_18 nl_local_16 = nl_loop_carry_48_1;
                (void)nl_local_16;
                const uint8_t nl_local_17 = nl_loop_carry_48_2;
                (void)nl_local_17;
                const nl_type_18 nl_pattern_3 = nl_local_16;
                const uintptr_t nl_local_18 = nl_pattern_3.f0;
                (void)nl_local_18;
                const uint8_t nl_local_19 = nl_pattern_3.f1;
                (void)nl_local_19;
                const uintptr_t nl_local_20 = nl_pattern_3.f2;
                (void)nl_local_20;
                const uint8_t nl_local_21 = nl_pattern_3.f3;
                (void)nl_local_21;
                const _Bool nl_binary_10 = nl_local_15 < ((size_t)UINTMAX_C(2));
                if (nl_binary_10) {
                    const _Bool nl_actual_2_0 = nl_local_1;
                    const uint8_t nl_call_2 = nl_fn_12(nl_actual_2_0);
                    const uint8_t nl_local_23 = nl_call_2;
                    (void)nl_local_23;
                    const uint8_t nl_int_8_0 = nl_local_23;
                    const uint8_t nl_int_8_1 = 0;
                    const _Bool nl_binary_8 = (_Bool)((uintmax_t)nl_int_8_0 == (uintmax_t)nl_int_8_1);
                    if (nl_binary_8) {
                        uintptr_t nl_loan_result_2;
                        {
                            nl_loan_result_2 = nl_local_18;
                        }
                        const uintptr_t nl_local_25 = nl_loan_result_2;
                        (void)nl_local_25;
                        const uintptr_t nl_local_26 = nl_local_25;
                        (void)nl_local_26;
                        nl_release_one((void *)nl_local_7);
                        nl_release_one((void *)nl_local_20);
                        return ((size_t)UINTMAX_C(41));
                    } else {
                        const size_t nl_int_4_0 = nl_local_15;
                        const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                        const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                        const size_t nl_loop_next_15_0 = nl_binary_4;
                        const uintptr_t nl_member_7 = nl_local_18;
                        const uint8_t nl_member_9 = nl_local_19;
                        const uintptr_t nl_member_11 = nl_local_20;
                        const uint8_t nl_member_13 = nl_local_23;
                        const nl_type_18 nl_product_5 = { .f0 = nl_member_7, .f1 = nl_member_9, .f2 = nl_member_11, .f3 = nl_member_13, };
                        const nl_type_18 nl_loop_next_15_1 = nl_product_5;
                        const uint8_t nl_loop_next_15_2 = nl_local_23;
                        nl_loop_carry_48 = nl_loop_next_15_0;
                        nl_loop_carry_48_1 = nl_loop_next_15_1;
                        nl_loop_carry_48_2 = nl_loop_next_15_2;
                        continue;
                    }
                } else {
                    if (nl_local_2) {
                        {
                            const uintptr_t *const nl_local_22 = &nl_local_8;
                            (void)nl_local_22;
                            const uintptr_t *const nl_actual_8_0 = nl_local_22;
                            const size_t nl_actual_8_1 = ((size_t)UINTMAX_C(1));
                            const uint8_t nl_actual_8_2 = (uint8_t)91;
                            ((unsigned char *)*nl_actual_8_0)[nl_actual_8_1] = nl_actual_8_2;
                        }
                        const uintptr_t nl_member_14 = nl_local_18;
                        const uint8_t nl_member_16 = nl_local_19;
                        const uintptr_t nl_member_18 = nl_local_20;
                        const uint8_t nl_member_20 = nl_local_17;
                        const nl_type_18 nl_product_12 = { .f0 = nl_member_14, .f1 = nl_member_16, .f2 = nl_member_18, .f3 = nl_member_20, };
                        nl_loop_value_48 = nl_product_12;
                        break;
                    } else {
                        {
                            const uintptr_t *const nl_local_22 = &nl_local_8;
                            (void)nl_local_22;
                            const uintptr_t *const nl_actual_8_0 = nl_local_22;
                            const size_t nl_actual_8_1 = ((size_t)UINTMAX_C(1));
                            const uint8_t nl_actual_8_2 = (uint8_t)107;
                            ((unsigned char *)*nl_actual_8_0)[nl_actual_8_1] = nl_actual_8_2;
                        }
                        const uintptr_t nl_member_14 = nl_local_18;
                        const uint8_t nl_member_16 = nl_local_19;
                        const uintptr_t nl_member_18 = nl_local_20;
                        const uint8_t nl_member_20 = nl_local_21;
                        const nl_type_18 nl_product_12 = { .f0 = nl_member_14, .f1 = nl_member_16, .f2 = nl_member_18, .f3 = nl_member_20, };
                        nl_loop_value_48 = nl_product_12;
                        break;
                    }
                }
            }
            const nl_type_18 nl_local_15 = nl_loop_value_48;
            (void)nl_local_15;
            const nl_type_18 nl_pattern_52 = nl_local_15;
            const uintptr_t nl_local_16 = nl_pattern_52.f0;
            (void)nl_local_16;
            const uint8_t nl_local_17 = nl_pattern_52.f1;
            (void)nl_local_17;
            const uintptr_t nl_local_18 = nl_pattern_52.f2;
            (void)nl_local_18;
            const uint8_t nl_local_19 = nl_pattern_52.f3;
            (void)nl_local_19;
            uint8_t nl_loan_result_57;
            {
                const uintptr_t *const nl_local_20 = &nl_local_8;
                (void)nl_local_20;
                const uintptr_t *const nl_actual_61_0 = nl_local_20;
                const size_t nl_actual_61_1 = ((size_t)UINTMAX_C(0));
                const uint8_t nl_raw_byte_61 = ((const unsigned char *)*nl_actual_61_0)[nl_actual_61_1];
                (void)nl_raw_byte_61;
                nl_loan_result_57 = (uint8_t)nl_raw_byte_61;
            }
            const uint8_t nl_local_21 = nl_loan_result_57;
            (void)nl_local_21;
            uint8_t nl_loan_result_65;
            {
                const uintptr_t *const nl_local_22 = &nl_local_8;
                (void)nl_local_22;
                const uintptr_t *const nl_actual_69_0 = nl_local_22;
                const size_t nl_actual_69_1 = ((size_t)UINTMAX_C(1));
                const uint8_t nl_raw_byte_69 = ((const unsigned char *)*nl_actual_69_0)[nl_actual_69_1];
                (void)nl_raw_byte_69;
                nl_loan_result_65 = (uint8_t)nl_raw_byte_69;
            }
            const uint8_t nl_local_23 = nl_loan_result_65;
            (void)nl_local_23;
            uint8_t nl_loan_result_73;
            {
                const nl_type_14 *const nl_grant_ref_77 = (const nl_type_14 *)nl_local_16;
                const nl_type_14 *const nl_local_25 = nl_grant_ref_77;
                (void)nl_local_25;
                const uint8_t *const nl_field_ref_81 = &(nl_local_25->f0);
                const uint8_t nl_read_82 = *nl_field_ref_81;
                nl_loan_result_73 = nl_read_82;
            }
            const uint8_t nl_local_26 = nl_loan_result_73;
            (void)nl_local_26;
            const uint8_t nl_int_87_0 = nl_local_26;
            const uint8_t nl_int_87_1 = 61;
            const _Bool nl_binary_87 = (_Bool)((uintmax_t)nl_int_87_0 == (uintmax_t)nl_int_87_1);
            _Bool nl_if_value_3_88;
            if (nl_binary_87) {
                const uint8_t nl_int_4_0 = nl_local_21;
                const uint8_t nl_int_4_1 = 31;
                const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
                nl_if_value_3_88 = nl_binary_4;
            } else {
                nl_if_value_3_88 = 0;
            }
            if (!(nl_if_value_3_88)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            if (nl_local_2) {
                const uint8_t nl_int_4_0 = nl_local_23;
                const uint8_t nl_int_4_1 = 91;
                const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
                if (!(nl_binary_4)) {
                    fputs("NewLang: assertion failed\n", stderr);
                    abort();
                }
            } else {
                const uint8_t nl_int_4_0 = nl_local_23;
                const uint8_t nl_int_4_1 = 107;
                const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
                if (!(nl_binary_4)) {
                    fputs("NewLang: assertion failed\n", stderr);
                    abort();
                }
            }
            if (nl_local_1) {
                const uint8_t nl_int_4_0 = nl_local_19;
                const uint8_t nl_int_4_1 = 59;
                const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
                if (!(nl_binary_4)) {
                    fputs("NewLang: assertion failed\n", stderr);
                    abort();
                }
            } else {
                const uint8_t nl_int_4_0 = nl_local_19;
                const uint8_t nl_int_4_1 = 83;
                const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
                if (!(nl_binary_4)) {
                    fputs("NewLang: assertion failed\n", stderr);
                    abort();
                }
            }
            uintptr_t nl_loan_result_97;
            {
                nl_loan_result_97 = nl_local_16;
            }
            const uintptr_t nl_local_28 = nl_loan_result_97;
            (void)nl_local_28;
            const uintptr_t nl_local_29 = nl_local_28;
            (void)nl_local_29;
            nl_release_one((void *)nl_local_7);
            nl_release_one((void *)nl_local_18);
            nl_match_value_2_8 = (size_t)nl_local_19;
        }
        nl_match_value_1_3 = nl_match_value_2_8;
    }
    return nl_match_value_1_3;
}

static void nl_fn_13(void)
{
    const _Bool nl_actual_2_0 = ((_Bool)0);
    const _Bool nl_actual_2_1 = ((_Bool)1);
    const size_t nl_call_2 = nl_fn_11(nl_actual_2_0, nl_actual_2_1);
    const size_t nl_local_3 = nl_call_2;
    (void)nl_local_3;
    const _Bool nl_actual_7_0 = ((_Bool)1);
    const _Bool nl_actual_7_1 = ((_Bool)0);
    const size_t nl_call_7 = nl_fn_11(nl_actual_7_0, nl_actual_7_1);
    const size_t nl_local_6 = nl_call_7;
    (void)nl_local_6;
    const _Bool nl_binary_14 = nl_local_3 == ((size_t)UINTMAX_C(83));
    _Bool nl_if_value_1_15;
    if (nl_binary_14) {
        nl_if_value_1_15 = 1;
    } else {
        const _Bool nl_binary_4 = nl_local_3 == ((size_t)UINTMAX_C(0));
        _Bool nl_if_value_2_5;
        if (nl_binary_4) {
            nl_if_value_2_5 = 1;
        } else {
            const _Bool nl_binary_4 = nl_local_3 == ((size_t)UINTMAX_C(12));
            _Bool nl_if_value_3_5;
            if (nl_binary_4) {
                nl_if_value_3_5 = 1;
            } else {
                const _Bool nl_binary_4 = nl_local_3 == ((size_t)UINTMAX_C(41));
                nl_if_value_3_5 = nl_binary_4;
            }
            nl_if_value_2_5 = nl_if_value_3_5;
        }
        nl_if_value_1_15 = nl_if_value_2_5;
    }
    if (!(nl_if_value_1_15)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_20 = nl_local_6 == ((size_t)UINTMAX_C(59));
    _Bool nl_if_value_1_21;
    if (nl_binary_20) {
        nl_if_value_1_21 = 1;
    } else {
        const _Bool nl_binary_4 = nl_local_6 == ((size_t)UINTMAX_C(0));
        _Bool nl_if_value_2_5;
        if (nl_binary_4) {
            nl_if_value_2_5 = 1;
        } else {
            const _Bool nl_binary_4 = nl_local_6 == ((size_t)UINTMAX_C(12));
            _Bool nl_if_value_3_5;
            if (nl_binary_4) {
                nl_if_value_3_5 = 1;
            } else {
                const _Bool nl_binary_4 = nl_local_6 == ((size_t)UINTMAX_C(41));
                nl_if_value_3_5 = nl_binary_4;
            }
            nl_if_value_2_5 = nl_if_value_3_5;
        }
        nl_if_value_1_21 = nl_if_value_2_5;
    }
    if (!(nl_if_value_1_21)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_13();
    return 0;
}
