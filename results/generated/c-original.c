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
typedef struct { uint8_t f0; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 1 && _Alignof(nl_type_12) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
typedef struct { uintptr_t f0; uintptr_t f1; uint8_t f2; size_t f3; } nl_type_14;
_Static_assert(sizeof(nl_type_14) == 32 && _Alignof(nl_type_14) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_14, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_14, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_14, f2) == 16, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_14, f3) == 24, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_heap_array some; }; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 24 && _Alignof(nl_type_11) == 8 && offsetof(nl_type_11, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_11, some) == 8 && sizeof(nl_heap_array) == 16 && _Alignof(nl_heap_array) == 8, "NewLang payload target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_6;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_6;
static void nl_fn_10(void);
static nl_type_11 nl_fn_14(const nl_heap_array nl_local_6);
static nl_type_11 nl_fn_12(const nl_heap_array nl_local_5);
static uint8_t nl_fn_11(void);
static void nl_fn_13(void);

static void nl_fn_10(void)
{
    _Static_assert(sizeof(nl_type_12) == 1 && _Alignof(nl_type_12) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(nl_type_12));
    if (!nl_grant_3) {
    } else {
        const nl_grant_bundle nl_local_2 = {nl_grant_3, nl_grant_3};
        (void)nl_local_2;
        const nl_grant_bundle nl_pattern_4 = nl_local_2;
        const uintptr_t nl_local_3 = nl_pattern_4.f0;
        (void)nl_local_3;
        const uintptr_t nl_local_4 = nl_pattern_4.f1;
        (void)nl_local_4;
        const uintptr_t nl_local_5 = nl_local_4;
        (void)nl_local_5;
        const uint8_t nl_local_6 = 0;
        (void)nl_local_6;
        uintptr_t nl_loan_result_14;
        {
            const uint8_t nl_member_20 = 17;
            const nl_type_12 nl_product_18 = { .f0 = nl_member_20, };
            *(nl_type_12 *)nl_local_5 = nl_product_18;
            nl_loan_result_14 = nl_local_5;
        }
        const uintptr_t nl_local_8 = nl_loan_result_14;
        (void)nl_local_8;
        const uintptr_t nl_member_26 = nl_local_8;
        const uintptr_t nl_member_28 = nl_local_3;
        const uint8_t nl_member_30 = nl_local_6;
        const size_t nl_member_32 = ((size_t)UINTMAX_C(0));
        const nl_type_14 nl_product_24 = { .f0 = nl_member_26, .f1 = nl_member_28, .f2 = nl_member_30, .f3 = nl_member_32, };
        const nl_type_14 nl_local_9 = nl_product_24;
        (void)nl_local_9;
        nl_type_14 nl_loop_value_37;
        size_t nl_loop_carry_37 = ((size_t)UINTMAX_C(0));
        nl_type_14 nl_loop_carry_37_1 = nl_local_9;
        for (;;) {
            const size_t nl_local_10 = nl_loop_carry_37;
            (void)nl_local_10;
            const nl_type_14 nl_local_11 = nl_loop_carry_37_1;
            (void)nl_local_11;
            const nl_type_14 nl_pattern_3 = nl_local_11;
            const uintptr_t nl_local_12 = nl_pattern_3.f0;
            (void)nl_local_12;
            const uintptr_t nl_local_13 = nl_pattern_3.f1;
            (void)nl_local_13;
            const uint8_t nl_local_14 = nl_pattern_3.f2;
            (void)nl_local_14;
            const size_t nl_local_15 = nl_pattern_3.f3;
            (void)nl_local_15;
            const _Bool nl_binary_10 = nl_local_10 < ((size_t)UINTMAX_C(3));
            if (nl_binary_10) {
                const uintptr_t nl_member_4 = nl_local_12;
                const uintptr_t nl_member_6 = nl_local_13;
                const uint8_t nl_member_8 = nl_local_14;
                const size_t nl_int_11_0 = nl_local_10;
                const size_t nl_int_11_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_11 = (size_t)((uintmax_t)nl_int_11_0 + (uintmax_t)nl_int_11_1);
                const size_t nl_member_12 = nl_binary_11;
                const nl_type_14 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, .f2 = nl_member_8, .f3 = nl_member_12, };
                const nl_type_14 nl_local_16 = nl_product_2;
                (void)nl_local_16;
                const size_t nl_int_17_0 = nl_local_10;
                const size_t nl_int_17_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_17 = (size_t)((uintmax_t)nl_int_17_0 + (uintmax_t)nl_int_17_1);
                const size_t nl_loop_next_19_0 = nl_binary_17;
                const nl_type_14 nl_loop_next_19_1 = nl_local_16;
                nl_loop_carry_37 = nl_loop_next_19_0;
                nl_loop_carry_37_1 = nl_loop_next_19_1;
                continue;
            } else {
                const uintptr_t nl_member_4 = nl_local_12;
                const uintptr_t nl_member_6 = nl_local_13;
                const uint8_t nl_member_8 = nl_local_14;
                const size_t nl_member_10 = nl_local_15;
                const nl_type_14 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, .f2 = nl_member_8, .f3 = nl_member_10, };
                nl_loop_value_37 = nl_product_2;
                break;
            }
        }
        const nl_type_14 nl_local_10 = nl_loop_value_37;
        (void)nl_local_10;
        const nl_type_14 nl_pattern_41 = nl_local_10;
        const uintptr_t nl_local_11 = nl_pattern_41.f0;
        (void)nl_local_11;
        const uintptr_t nl_local_12 = nl_pattern_41.f1;
        (void)nl_local_12;
        const uint8_t nl_local_13 = nl_pattern_41.f2;
        (void)nl_local_13;
        const size_t nl_local_14 = nl_pattern_41.f3;
        (void)nl_local_14;
        uint8_t nl_loan_result_46;
        {
            const nl_type_12 *const nl_grant_ref_50 = (const nl_type_12 *)nl_local_11;
            const nl_type_12 *const nl_local_16 = nl_grant_ref_50;
            (void)nl_local_16;
            const uint8_t *const nl_field_ref_54 = &(nl_local_16->f0);
            const uint8_t nl_read_55 = *nl_field_ref_54;
            nl_loan_result_46 = nl_read_55;
        }
        const uint8_t nl_local_17 = nl_loan_result_46;
        (void)nl_local_17;
        const uint8_t nl_int_60_0 = nl_local_17;
        const uint8_t nl_int_60_1 = 17;
        const _Bool nl_binary_60 = (_Bool)((uintmax_t)nl_int_60_0 == (uintmax_t)nl_int_60_1);
        _Bool nl_if_value_2_61;
        if (nl_binary_60) {
            const _Bool nl_binary_4 = nl_local_14 == ((size_t)UINTMAX_C(3));
            nl_if_value_2_61 = nl_binary_4;
        } else {
            nl_if_value_2_61 = 0;
        }
        if (!(nl_if_value_2_61)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        uintptr_t nl_loan_result_64;
        {
            nl_loan_result_64 = nl_local_11;
        }
        const uintptr_t nl_local_19 = nl_loan_result_64;
        (void)nl_local_19;
        const uintptr_t nl_local_20 = nl_local_19;
        (void)nl_local_20;
        nl_release_one((void *)nl_local_12);
    }
    return;
}

static nl_type_11 nl_fn_14(const nl_heap_array nl_local_6)
{
    (void)nl_local_6;
    nl_type_11 nl_result_3 = {.tag = 1};
    if (nl_try_heap_array(&nl_result_3.some, ((size_t)UINTMAX_C(1)), sizeof(uint8_t)))
        nl_result_3.tag = 2;
    const nl_type_11 nl_matched_1_4 = nl_result_3;
    nl_type_11 nl_match_value_1_4;
    switch (nl_matched_1_4.tag) {
    case 1: {
        nl_release_heap(nl_local_6);
        nl_type_11 nl_result_5 = {.tag = 1};
        nl_match_value_1_4 = nl_result_5;
        break;
    }
    case 2: {
        const nl_heap_array nl_local_7 = nl_matched_1_4.some;
        (void)nl_local_7;
        nl_release_heap(nl_local_7);
        nl_type_11 nl_result_6 = {.tag = 2, .some = nl_local_6};
        nl_match_value_1_4 = nl_result_6;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_4;
}

static nl_type_11 nl_fn_12(const nl_heap_array nl_local_5)
{
    (void)nl_local_5;
    const nl_heap_array nl_actual_2_0 = nl_local_5;
    const nl_type_11 nl_call_2 = nl_fn_14(nl_actual_2_0);
    return nl_call_2;
}

static uint8_t nl_fn_11(void)
{
    nl_type_11 nl_result_3 = {.tag = 1};
    if (nl_try_heap_array(&nl_result_3.some, ((size_t)UINTMAX_C(8)), sizeof(uint8_t)))
        nl_result_3.tag = 2;
    const nl_type_11 nl_matched_1_4 = nl_result_3;
    uint8_t nl_match_value_1_4;
    switch (nl_matched_1_4.tag) {
    case 1: {
        nl_match_value_1_4 = 0;
        break;
    }
    case 2: {
        nl_heap_array nl_local_1 = nl_matched_1_4.some;
        (void)nl_local_1;
        nl_fn_10();
        {
            nl_heap_array *const nl_local_2 = &nl_local_1;
            (void)nl_local_2;
            nl_heap_array *const nl_actual_8_0 = nl_local_2;
            const nl_write_span_type_6 nl_span_8 = { (uint8_t *)nl_actual_8_0->data, nl_actual_8_0->length };
            (void)nl_span_8;
            const nl_write_span_type_6 nl_actual_10_0 = nl_span_8;
            const size_t nl_actual_10_1 = ((size_t)UINTMAX_C(3));
            uint8_t *const nl_span_10 = nl_actual_10_0.data + nl_actual_10_1;
            (void)nl_span_10;
            const uint8_t nl_incoming_6 = 73;
            *nl_span_10 = nl_incoming_6;
        }
        size_t nl_loan_result_14;
        {
            const nl_heap_array *const nl_local_3 = &nl_local_1;
            (void)nl_local_3;
            const nl_heap_array *const nl_actual_17_0 = nl_local_3;
            const nl_read_span_type_6 nl_span_17 = { (uint8_t *)nl_actual_17_0->data, nl_actual_17_0->length };
            (void)nl_span_17;
            const nl_read_span_type_6 nl_actual_18_0 = nl_span_17;
            const size_t nl_span_length_18 = nl_actual_18_0.length;
            nl_loan_result_14 = nl_span_length_18;
        }
        const size_t nl_local_4 = nl_loan_result_14;
        (void)nl_local_4;
        const nl_heap_array nl_actual_21_0 = nl_local_1;
        const nl_type_11 nl_call_21 = nl_fn_12(nl_actual_21_0);
        const nl_type_11 nl_matched_2_23 = nl_call_21;
        uint8_t nl_match_value_2_23;
        switch (nl_matched_2_23.tag) {
        case 1: {
            nl_match_value_2_23 = 0;
            break;
        }
        case 2: {
            const nl_heap_array nl_local_7 = nl_matched_2_23.some;
            (void)nl_local_7;
            uint8_t nl_loan_result_2;
            {
                const nl_heap_array *const nl_local_8 = &nl_local_7;
                (void)nl_local_8;
                const nl_heap_array *const nl_actual_5_0 = nl_local_8;
                const nl_read_span_type_6 nl_span_5 = { (uint8_t *)nl_actual_5_0->data, nl_actual_5_0->length };
                (void)nl_span_5;
                const nl_read_span_type_6 nl_local_9 = nl_span_5;
                (void)nl_local_9;
                const _Bool nl_binary_10 = ((size_t)UINTMAX_C(3)) < nl_local_4;
                uint8_t nl_if_value_4_11;
                if (nl_binary_10) {
                    const nl_read_span_type_6 nl_actual_4_0 = nl_local_9;
                    const size_t nl_actual_4_1 = ((size_t)UINTMAX_C(3));
                    const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
                    (void)nl_span_4;
                    const uint8_t nl_read_5 = *nl_span_4;
                    nl_if_value_4_11 = nl_read_5;
                } else {
                    nl_if_value_4_11 = 0;
                }
                nl_loan_result_2 = nl_if_value_4_11;
            }
            const uint8_t nl_local_10 = nl_loan_result_2;
            (void)nl_local_10;
            nl_release_heap(nl_local_7);
            nl_match_value_2_23 = nl_local_10;
            break;
        }
        default: abort();
        }
        nl_match_value_1_4 = nl_match_value_2_23;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_4;
}

static void nl_fn_13(void)
{
    const uint8_t nl_call_2 = nl_fn_11();
    const uint8_t nl_local_1 = nl_call_2;
    (void)nl_local_1;
    const uint8_t nl_int_7_0 = nl_local_1;
    const uint8_t nl_int_7_1 = 73;
    const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 == (uintmax_t)nl_int_7_1);
    if (nl_binary_7) {
        nl_type_11 nl_result_3 = {.tag = 1};
        if (nl_try_heap_array(&nl_result_3.some, ((size_t)UINTMAX_C(3)), sizeof(uint8_t)))
            nl_result_3.tag = 2;
        const nl_type_11 nl_matched_2_4 = nl_result_3;
        switch (nl_matched_2_4.tag) {
        case 1: {
            break;
        }
        case 2: {
            const nl_heap_array nl_local_2 = nl_matched_2_4.some;
            (void)nl_local_2;
            nl_release_heap(nl_local_2);
            break;
        }
        default: abort();
        }
    } else {
    }
    return;
}

int main(void)
{
    nl_fn_13();
    return 0;
}
