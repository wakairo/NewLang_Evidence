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
typedef struct { uintptr_t f0, f1; } nl_grant_bundle;
/* Preserve actual allocator outcomes through host optimization. */
static void *(*volatile nl_allocate_one)(size_t) = malloc;
static void (*volatile nl_release_one)(void *) = free;
typedef struct { uint8_t f0; uint8_t f1; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 2 && _Alignof(nl_type_11) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 1, "NewLang nominal field layout");
typedef struct { uintptr_t f0; uintptr_t f1; uint8_t f2; } nl_type_13;
_Static_assert(sizeof(nl_type_13) == 24 && _Alignof(nl_type_13) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_13, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_13, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_13, f2) == 16, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_type_13 variant_2; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 32 && _Alignof(nl_type_10) == 8 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_2) == 8 && sizeof(nl_type_13) == 24 && _Alignof(nl_type_13) == 8, "NewLang payload target layout");
static nl_type_10 nl_fn_11(const uint8_t nl_local_1);
static uint8_t nl_fn_10_2(const nl_type_10 nl_local_10);
static void nl_fn_12(void);

static nl_type_10 nl_fn_11(const uint8_t nl_local_1)
{
    (void)nl_local_1;
    nl_type_10 nl_match_value_1_3;
    _Static_assert(sizeof(nl_type_11) == 2 && _Alignof(nl_type_11) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(nl_type_11));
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
            const uint8_t nl_member_20 = 2;
            const uint8_t nl_member_22 = nl_local_1;
            const nl_type_11 nl_product_18 = { .f0 = nl_member_20, .f1 = nl_member_22, };
            *(nl_type_11 *)nl_local_5 = nl_product_18;
            nl_loan_result_14 = nl_local_5;
        }
        const uintptr_t nl_local_8 = nl_loan_result_14;
        (void)nl_local_8;
        const uintptr_t nl_member_28 = nl_local_3;
        const uintptr_t nl_member_30 = nl_local_8;
        const uint8_t nl_member_32 = nl_local_6;
        const nl_type_13 nl_product_26 = { .f0 = nl_member_28, .f1 = nl_member_30, .f2 = nl_member_32, };
        nl_type_10 nl_result_33 = {.tag = 2, .variant_2 = nl_product_26};
        nl_match_value_1_3 = nl_result_33;
    }
    return nl_match_value_1_3;
}

static uint8_t nl_fn_10_2(const nl_type_10 nl_local_10)
{
    (void)nl_local_10;
    const nl_type_10 nl_matched_1_3 = nl_local_10;
    uint8_t nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 1: {
        nl_match_value_1_3 = 0;
        break;
    }
    case 2: {
        const nl_type_13 nl_local_11 = nl_matched_1_3.variant_2;
        (void)nl_local_11;
        const nl_type_13 nl_pattern_3 = nl_local_11;
        const uint8_t nl_local_12 = nl_pattern_3.f2;
        (void)nl_local_12;
        const uintptr_t nl_local_13 = nl_pattern_3.f0;
        (void)nl_local_13;
        const uintptr_t nl_local_14 = nl_pattern_3.f1;
        (void)nl_local_14;
        nl_type_11 nl_loan_result_7;
        {
            const nl_type_11 *const nl_grant_ref_11 = (const nl_type_11 *)nl_local_14;
            const nl_type_11 nl_read_12 = *nl_grant_ref_11;
            nl_loan_result_7 = nl_read_12;
        }
        const nl_type_11 nl_local_16 = nl_loan_result_7;
        (void)nl_local_16;
        uintptr_t nl_loan_result_15;
        {
            nl_loan_result_15 = nl_local_14;
        }
        const uintptr_t nl_local_18 = nl_loan_result_15;
        (void)nl_local_18;
        const uintptr_t nl_local_19 = nl_local_18;
        (void)nl_local_19;
        nl_release_one((void *)nl_local_13);
        nl_match_value_1_3 = nl_local_16.f1;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
}

static void nl_fn_12(void)
{
    const uint8_t nl_actual_2_0 = 31;
    const nl_type_10 nl_call_2 = nl_fn_11(nl_actual_2_0);
    const nl_type_10 nl_local_9 = nl_call_2;
    (void)nl_local_9;
    const nl_type_10 nl_actual_6_0 = nl_local_9;
    const uint8_t nl_call_6 = nl_fn_10_2(nl_actual_6_0);
    const uint8_t nl_local_11 = nl_call_6;
    (void)nl_local_11;
    const uint8_t nl_int_12_0 = nl_local_11;
    const uint8_t nl_int_12_1 = 31;
    const _Bool nl_binary_12 = (_Bool)((uintmax_t)nl_int_12_0 == (uintmax_t)nl_int_12_1);
    _Bool nl_if_value_1_13;
    if (nl_binary_12) {
        nl_if_value_1_13 = 1;
    } else {
        const uint8_t nl_int_4_0 = nl_local_11;
        const uint8_t nl_int_4_1 = 0;
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
        nl_if_value_1_13 = nl_binary_4;
    }
    if (!(nl_if_value_1_13)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_12();
    return 0;
}
