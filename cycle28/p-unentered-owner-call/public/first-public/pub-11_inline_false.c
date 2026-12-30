#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdlib.h>
#include <stddef.h>
typedef struct { uintptr_t f0, f1; } nl_grant_bundle;
/* Preserve actual allocator outcomes through host optimization. */
static void *(*volatile nl_allocate_one)(size_t) = malloc;
static void (*volatile nl_release_one)(void *) = free;
typedef struct { uint8_t f0; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 1 && _Alignof(nl_type_12) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
typedef struct { uintptr_t f0; uintptr_t f1; uint8_t f2; } nl_type_14;
_Static_assert(sizeof(nl_type_14) == 24 && _Alignof(nl_type_14) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_14, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_14, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_14, f2) == 16, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_type_14 variant_2; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 32 && _Alignof(nl_type_10) == 8 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_2) == 8 && sizeof(nl_type_14) == 24 && _Alignof(nl_type_14) == 8, "NewLang payload target layout");
typedef struct { uint8_t tag; union { nl_type_14 variant_2; }; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 32 && _Alignof(nl_type_11) == 8 && offsetof(nl_type_11, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_11, variant_2) == 8 && sizeof(nl_type_14) == 24 && _Alignof(nl_type_14) == 8, "NewLang payload target layout");
static uint8_t nl_fn_10_1(const nl_type_10 nl_local_11);
static nl_type_11 nl_fn_12_2(const nl_type_14 nl_local_9, const _Bool nl_local_10);
static void nl_fn_11(void);

static uint8_t nl_fn_10_1(const nl_type_10 nl_local_11)
{
    (void)nl_local_11;
    const nl_type_10 nl_matched_1_3 = nl_local_11;
    uint8_t nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 2: {
        const nl_type_14 nl_local_12 = nl_matched_1_3.variant_2;
        (void)nl_local_12;
        const nl_type_14 nl_pattern_3 = nl_local_12;
        const uintptr_t nl_local_13 = nl_pattern_3.f0;
        (void)nl_local_13;
        const uintptr_t nl_local_14 = nl_pattern_3.f1;
        (void)nl_local_14;
        const uint8_t nl_local_15 = nl_pattern_3.f2;
        (void)nl_local_15;
        nl_type_12 nl_loan_result_7;
        {
            const nl_type_12 *const nl_grant_ref_11 = (const nl_type_12 *)nl_local_13;
            const nl_type_12 *const nl_local_17 = nl_grant_ref_11;
            (void)nl_local_17;
            const nl_type_12 nl_read_15 = *nl_local_17;
            nl_loan_result_7 = nl_read_15;
        }
        const nl_type_12 nl_local_18 = nl_loan_result_7;
        (void)nl_local_18;
        uintptr_t nl_loan_result_18;
        {
            nl_loan_result_18 = nl_local_13;
        }
        const uintptr_t nl_local_20 = nl_loan_result_18;
        (void)nl_local_20;
        const uintptr_t nl_local_21 = nl_local_20;
        (void)nl_local_21;
        nl_release_one((void *)nl_local_14);
        nl_match_value_1_3 = nl_local_18.f0;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
}

static nl_type_11 nl_fn_12_2(const nl_type_14 nl_local_9, const _Bool nl_local_10)
{
    (void)nl_local_9;
    (void)nl_local_10;
    nl_type_11 nl_if_value_1_3;
    if (nl_local_10) {
        nl_type_11 nl_result_3 = {.tag = 2, .variant_2 = nl_local_9};
        nl_if_value_1_3 = nl_result_3;
    } else {
        nl_type_10 nl_result_4 = {.tag = 2, .variant_2 = nl_local_9};
        const nl_type_10 nl_actual_2_0 = nl_result_4;
        const uint8_t nl_call_2 = nl_fn_10_1(nl_actual_2_0);
        const uint8_t nl_local_22 = nl_call_2;
        (void)nl_local_22;
        nl_type_11 nl_result_7 = {.tag = 1};
        nl_if_value_1_3 = nl_result_7;
    }
    return nl_if_value_1_3;
}

static void nl_fn_11(void)
{
    _Static_assert(sizeof(nl_type_12) == 1 && _Alignof(nl_type_12) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(nl_type_12));
    if (!nl_grant_3) {
    } else {
        const nl_grant_bundle nl_local_1 = {nl_grant_3, nl_grant_3};
        (void)nl_local_1;
        const nl_grant_bundle nl_pattern_4 = nl_local_1;
        const uintptr_t nl_local_2 = nl_pattern_4.f0;
        (void)nl_local_2;
        const uintptr_t nl_local_3 = nl_pattern_4.f1;
        (void)nl_local_3;
        const uintptr_t nl_local_4 = nl_local_3;
        (void)nl_local_4;
        const uint8_t nl_local_5 = 0;
        (void)nl_local_5;
        uintptr_t nl_loan_result_14;
        {
            const uint8_t nl_member_20 = 5;
            const nl_type_12 nl_product_18 = { .f0 = nl_member_20, };
            *(nl_type_12 *)nl_local_4 = nl_product_18;
            nl_loan_result_14 = nl_local_4;
        }
        const uintptr_t nl_local_7 = nl_loan_result_14;
        (void)nl_local_7;
        const uintptr_t nl_member_26 = nl_local_7;
        const uintptr_t nl_member_28 = nl_local_2;
        const uint8_t nl_member_30 = nl_local_5;
        const nl_type_14 nl_product_24 = { .f0 = nl_member_26, .f1 = nl_member_28, .f2 = nl_member_30, };
        const nl_type_14 nl_local_8 = nl_product_24;
        (void)nl_local_8;
        const nl_type_14 nl_actual_33_0 = nl_local_8;
        const _Bool nl_actual_33_1 = ((_Bool)0);
        const nl_type_11 nl_call_33 = nl_fn_12_2(nl_actual_33_0, nl_actual_33_1);
        const nl_type_11 nl_matched_2_36 = nl_call_33;
        switch (nl_matched_2_36.tag) {
        case 1: {
            break;
        }
        default: abort();
        }
    }
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
