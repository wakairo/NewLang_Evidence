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
typedef struct { uint8_t f0; } nl_type_13;
_Static_assert(sizeof(nl_type_13) == 1 && _Alignof(nl_type_13) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_13, f0) == 0, "NewLang nominal field layout");
typedef struct { uintptr_t f0; uintptr_t f1; uint8_t f2; } nl_type_15;
_Static_assert(sizeof(nl_type_15) == 24 && _Alignof(nl_type_15) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_15, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_15, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_15, f2) == 16, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_type_15 variant_2; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 32 && _Alignof(nl_type_10) == 8 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_2) == 8 && sizeof(nl_type_15) == 24 && _Alignof(nl_type_15) == 8, "NewLang payload target layout");
typedef struct { uint8_t tag; union { nl_heap_array some; }; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 24 && _Alignof(nl_type_12) == 8 && offsetof(nl_type_12, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_12, some) == 8 && sizeof(nl_heap_array) == 16 && _Alignof(nl_heap_array) == 8, "NewLang payload target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_6;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_6;
static nl_type_10 nl_fn_13(const uint8_t nl_local_1);
static uint8_t nl_fn_10_2(const nl_type_10 nl_local_19);
static _Bool nl_fn_14(void);
static uint8_t nl_fn_10_4(const nl_type_10 nl_local_23);
static uint8_t nl_fn_10_5(const nl_type_10 nl_local_23);
static nl_type_10 nl_fn_11_6(const nl_type_10 nl_local_20, const nl_type_10 nl_local_21, const _Bool nl_local_22);
static uint8_t nl_fn_10_7(const nl_type_10 nl_local_36);
static void nl_fn_12(void);

static nl_type_10 nl_fn_13(const uint8_t nl_local_1)
{
    (void)nl_local_1;
    nl_type_10 nl_match_value_1_3;
    _Static_assert(sizeof(nl_type_13) == 1 && _Alignof(nl_type_13) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(nl_type_13));
    if (!nl_grant_3) {
        nl_type_10 nl_result_3 = {.tag = 1};
        nl_match_value_1_3 = nl_result_3;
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
            const uint8_t nl_member_20 = nl_local_1;
            const nl_type_13 nl_product_18 = { .f0 = nl_member_20, };
            *(nl_type_13 *)nl_local_5 = nl_product_18;
            nl_loan_result_14 = nl_local_5;
        }
        const uintptr_t nl_local_8 = nl_loan_result_14;
        (void)nl_local_8;
        const uintptr_t nl_member_26 = nl_local_8;
        const uintptr_t nl_member_28 = nl_local_3;
        const uint8_t nl_member_30 = nl_local_6;
        const nl_type_15 nl_product_24 = { .f0 = nl_member_26, .f1 = nl_member_28, .f2 = nl_member_30, };
        nl_type_10 nl_result_31 = {.tag = 2, .variant_2 = nl_product_24};
        nl_match_value_1_3 = nl_result_31;
    }
    return nl_match_value_1_3;
}

static uint8_t nl_fn_10_2(const nl_type_10 nl_local_19)
{
    (void)nl_local_19;
    const nl_type_10 nl_matched_1_3 = nl_local_19;
    uint8_t nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 1: {
        nl_match_value_1_3 = 0;
        break;
    }
    case 2: {
        const nl_type_15 nl_local_20 = nl_matched_1_3.variant_2;
        (void)nl_local_20;
        const nl_type_15 nl_pattern_3 = nl_local_20;
        const uintptr_t nl_local_21 = nl_pattern_3.f0;
        (void)nl_local_21;
        const uintptr_t nl_local_22 = nl_pattern_3.f1;
        (void)nl_local_22;
        const uint8_t nl_local_23 = nl_pattern_3.f2;
        (void)nl_local_23;
        nl_type_13 nl_loan_result_7;
        {
            const nl_type_13 *const nl_grant_ref_11 = (const nl_type_13 *)nl_local_21;
            const nl_type_13 *const nl_local_25 = nl_grant_ref_11;
            (void)nl_local_25;
            const nl_type_13 nl_read_15 = *nl_local_25;
            nl_loan_result_7 = nl_read_15;
        }
        const nl_type_13 nl_local_26 = nl_loan_result_7;
        (void)nl_local_26;
        uintptr_t nl_loan_result_18;
        {
            nl_loan_result_18 = nl_local_21;
        }
        const uintptr_t nl_local_28 = nl_loan_result_18;
        (void)nl_local_28;
        const uintptr_t nl_local_29 = nl_local_28;
        (void)nl_local_29;
        {
            void (*volatile nl_release_one)(void *) = free;
            nl_release_one((void *)nl_local_22);
        }
        nl_match_value_1_3 = nl_local_26.f0;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
}

static _Bool nl_fn_14(void)
{
    nl_type_12 nl_result_3 = {.tag = 1};
    if (nl_try_heap_array(&nl_result_3.some, ((size_t)UINTMAX_C(2)), sizeof(uint8_t)))
        nl_result_3.tag = 2;
    const nl_type_12 nl_matched_1_4 = nl_result_3;
    _Bool nl_match_value_1_4;
    switch (nl_matched_1_4.tag) {
    case 1: {
        nl_match_value_1_4 = ((_Bool)0);
        break;
    }
    case 2: {
        const nl_heap_array nl_local_23 = nl_matched_1_4.some;
        (void)nl_local_23;
        nl_release_heap(nl_local_23);
        nl_match_value_1_4 = ((_Bool)1);
        break;
    }
    default: abort();
    }
    return nl_match_value_1_4;
}

static uint8_t nl_fn_10_4(const nl_type_10 nl_local_23)
{
    (void)nl_local_23;
    const nl_type_10 nl_matched_1_3 = nl_local_23;
    uint8_t nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 2: {
        const nl_type_15 nl_local_24 = nl_matched_1_3.variant_2;
        (void)nl_local_24;
        const nl_type_15 nl_pattern_3 = nl_local_24;
        const uintptr_t nl_local_25 = nl_pattern_3.f0;
        (void)nl_local_25;
        const uintptr_t nl_local_26 = nl_pattern_3.f1;
        (void)nl_local_26;
        const uint8_t nl_local_27 = nl_pattern_3.f2;
        (void)nl_local_27;
        nl_type_13 nl_loan_result_7;
        {
            const nl_type_13 *const nl_grant_ref_11 = (const nl_type_13 *)nl_local_25;
            const nl_type_13 *const nl_local_29 = nl_grant_ref_11;
            (void)nl_local_29;
            const nl_type_13 nl_read_15 = *nl_local_29;
            nl_loan_result_7 = nl_read_15;
        }
        const nl_type_13 nl_local_30 = nl_loan_result_7;
        (void)nl_local_30;
        uintptr_t nl_loan_result_18;
        {
            nl_loan_result_18 = nl_local_25;
        }
        const uintptr_t nl_local_32 = nl_loan_result_18;
        (void)nl_local_32;
        const uintptr_t nl_local_33 = nl_local_32;
        (void)nl_local_33;
        {
            void (*volatile nl_release_one)(void *) = free;
            nl_release_one((void *)nl_local_26);
        }
        nl_match_value_1_3 = nl_local_30.f0;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
}

static uint8_t nl_fn_10_5(const nl_type_10 nl_local_23)
{
    (void)nl_local_23;
    const nl_type_10 nl_matched_1_3 = nl_local_23;
    uint8_t nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 1: {
        nl_match_value_1_3 = 0;
        break;
    }
    case 2: {
        const nl_type_15 nl_local_24 = nl_matched_1_3.variant_2;
        (void)nl_local_24;
        const nl_type_15 nl_pattern_3 = nl_local_24;
        const uintptr_t nl_local_25 = nl_pattern_3.f0;
        (void)nl_local_25;
        const uintptr_t nl_local_26 = nl_pattern_3.f1;
        (void)nl_local_26;
        const uint8_t nl_local_27 = nl_pattern_3.f2;
        (void)nl_local_27;
        nl_type_13 nl_loan_result_7;
        {
            const nl_type_13 *const nl_grant_ref_11 = (const nl_type_13 *)nl_local_25;
            const nl_type_13 *const nl_local_29 = nl_grant_ref_11;
            (void)nl_local_29;
            const nl_type_13 nl_read_15 = *nl_local_29;
            nl_loan_result_7 = nl_read_15;
        }
        const nl_type_13 nl_local_30 = nl_loan_result_7;
        (void)nl_local_30;
        uintptr_t nl_loan_result_18;
        {
            nl_loan_result_18 = nl_local_25;
        }
        const uintptr_t nl_local_32 = nl_loan_result_18;
        (void)nl_local_32;
        const uintptr_t nl_local_33 = nl_local_32;
        (void)nl_local_33;
        {
            void (*volatile nl_release_one)(void *) = free;
            nl_release_one((void *)nl_local_26);
        }
        nl_match_value_1_3 = nl_local_30.f0;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
}

static nl_type_10 nl_fn_11_6(const nl_type_10 nl_local_20, const nl_type_10 nl_local_21, const _Bool nl_local_22)
{
    (void)nl_local_20;
    (void)nl_local_21;
    (void)nl_local_22;
    _Bool nl_if_value_1_3;
    if (nl_local_22) {
        const _Bool nl_call_2 = nl_fn_14();
        nl_if_value_1_3 = nl_call_2;
    } else {
        nl_if_value_1_3 = 0;
    }
    nl_type_10 nl_if_value_1_4;
    if (nl_if_value_1_3) {
        const nl_type_10 nl_actual_2_0 = nl_local_21;
        const uint8_t nl_call_2 = nl_fn_10_4(nl_actual_2_0);
        const uint8_t nl_local_34 = nl_call_2;
        (void)nl_local_34;
        nl_if_value_1_4 = nl_local_20;
    } else {
        const nl_type_10 nl_actual_2_0 = nl_local_20;
        const uint8_t nl_call_2 = nl_fn_10_5(nl_actual_2_0);
        const uint8_t nl_local_24 = nl_call_2;
        (void)nl_local_24;
        nl_if_value_1_4 = nl_local_21;
    }
    return nl_if_value_1_4;
}

static uint8_t nl_fn_10_7(const nl_type_10 nl_local_36)
{
    (void)nl_local_36;
    const nl_type_10 nl_matched_1_3 = nl_local_36;
    uint8_t nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 1: {
        nl_match_value_1_3 = 0;
        break;
    }
    case 2: {
        const nl_type_15 nl_local_37 = nl_matched_1_3.variant_2;
        (void)nl_local_37;
        const nl_type_15 nl_pattern_3 = nl_local_37;
        const uintptr_t nl_local_38 = nl_pattern_3.f0;
        (void)nl_local_38;
        const uintptr_t nl_local_39 = nl_pattern_3.f1;
        (void)nl_local_39;
        const uint8_t nl_local_40 = nl_pattern_3.f2;
        (void)nl_local_40;
        nl_type_13 nl_loan_result_7;
        {
            const nl_type_13 *const nl_grant_ref_11 = (const nl_type_13 *)nl_local_38;
            const nl_type_13 *const nl_local_42 = nl_grant_ref_11;
            (void)nl_local_42;
            const nl_type_13 nl_read_15 = *nl_local_42;
            nl_loan_result_7 = nl_read_15;
        }
        const nl_type_13 nl_local_43 = nl_loan_result_7;
        (void)nl_local_43;
        uintptr_t nl_loan_result_18;
        {
            nl_loan_result_18 = nl_local_38;
        }
        const uintptr_t nl_local_45 = nl_loan_result_18;
        (void)nl_local_45;
        const uintptr_t nl_local_46 = nl_local_45;
        (void)nl_local_46;
        {
            void (*volatile nl_release_one)(void *) = free;
            nl_release_one((void *)nl_local_39);
        }
        nl_match_value_1_3 = nl_local_43.f0;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
}

static void nl_fn_12(void)
{
    const uint8_t nl_actual_2_0 = 5;
    const nl_type_10 nl_call_2 = nl_fn_13(nl_actual_2_0);
    const nl_type_10 nl_local_9 = nl_call_2;
    (void)nl_local_9;
    const uint8_t nl_actual_6_0 = 6;
    const nl_type_10 nl_call_6 = nl_fn_13(nl_actual_6_0);
    const nl_type_10 nl_local_18 = nl_call_6;
    (void)nl_local_18;
    const nl_type_10 nl_matched_1_11 = nl_local_18;
    switch (nl_matched_1_11.tag) {
    case 1: {
        const nl_type_10 nl_actual_2_0 = nl_local_9;
        const uint8_t nl_call_2 = nl_fn_10_2(nl_actual_2_0);
        const uint8_t nl_local_20 = nl_call_2;
        (void)nl_local_20;
        const uint8_t nl_int_8_0 = nl_local_20;
        const uint8_t nl_int_8_1 = 5;
        const _Bool nl_binary_8 = (_Bool)((uintmax_t)nl_int_8_0 <= (uintmax_t)nl_int_8_1);
        if (!(nl_binary_8)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        break;
    }
    case 2: {
        const nl_type_15 nl_local_19 = nl_matched_1_11.variant_2;
        (void)nl_local_19;
        const nl_type_10 nl_actual_2_0 = nl_local_9;
        nl_type_10 nl_result_5 = {.tag = 2, .variant_2 = nl_local_19};
        const nl_type_10 nl_actual_2_1 = nl_result_5;
        const _Bool nl_actual_2_2 = ((_Bool)1);
        const nl_type_10 nl_call_2 = nl_fn_11_6(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2);
        const nl_type_10 nl_local_35 = nl_call_2;
        (void)nl_local_35;
        const nl_type_10 nl_actual_9_0 = nl_local_35;
        const uint8_t nl_call_9 = nl_fn_10_7(nl_actual_9_0);
        const uint8_t nl_local_37 = nl_call_9;
        (void)nl_local_37;
        const uint8_t nl_int_15_0 = nl_local_37;
        const uint8_t nl_int_15_1 = 6;
        const _Bool nl_binary_15 = (_Bool)((uintmax_t)nl_int_15_0 <= (uintmax_t)nl_int_15_1);
        if (!(nl_binary_15)) {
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
    nl_fn_12();
    return 0;
}
