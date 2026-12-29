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
typedef struct { uint8_t tag; union { uintptr_t some; }; } nl_type_13;
_Static_assert(sizeof(nl_type_13) == 16 && _Alignof(nl_type_13) == 8 && offsetof(nl_type_13, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_13, some) == 8 && sizeof(uintptr_t) == 8 && _Alignof(uintptr_t) == 8, "NewLang payload target layout");
typedef struct { nl_type_13 f0; nl_type_13 f1; uint8_t f2; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 40 && _Alignof(nl_type_11) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 16, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f2) == 32, "NewLang nominal field layout");
typedef struct { uintptr_t f0; uintptr_t f1; uint8_t f2; } nl_type_14;
_Static_assert(sizeof(nl_type_14) == 24 && _Alignof(nl_type_14) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_14, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_14, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_14, f2) == 16, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_type_14 variant_2; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 32 && _Alignof(nl_type_10) == 8 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_2) == 8 && sizeof(nl_type_14) == 24 && _Alignof(nl_type_14) == 8, "NewLang payload target layout");
static uint8_t nl_fn_11(const nl_type_14 nl_local_11);
static nl_type_10 nl_fn_10(nl_type_10 *const nl_local_19, const nl_type_14 nl_local_20);
static void nl_fn_12(void);

static uint8_t nl_fn_11(const nl_type_14 nl_local_11)
{
    (void)nl_local_11;
    const nl_type_14 nl_pattern_3 = nl_local_11;
    const uintptr_t nl_local_12 = nl_pattern_3.f0;
    (void)nl_local_12;
    const uintptr_t nl_local_13 = nl_pattern_3.f1;
    (void)nl_local_13;
    const uint8_t nl_local_14 = nl_pattern_3.f2;
    (void)nl_local_14;
    uint8_t nl_loan_result_7;
    {
        const nl_type_11 *const nl_grant_ref_11 = (const nl_type_11 *)nl_local_12;
        const nl_type_11 *const nl_local_16 = nl_grant_ref_11;
        (void)nl_local_16;
        const uint8_t *const nl_field_ref_15 = &(nl_local_16->f2);
        const uint8_t nl_read_16 = *nl_field_ref_15;
        nl_loan_result_7 = nl_read_16;
    }
    const uint8_t nl_local_17 = nl_loan_result_7;
    (void)nl_local_17;
    uintptr_t nl_loan_result_19;
    {
        nl_loan_result_19 = nl_local_12;
    }
    const uintptr_t nl_local_19 = nl_loan_result_19;
    (void)nl_local_19;
    const uintptr_t nl_local_20 = nl_local_19;
    (void)nl_local_20;
    nl_release_one((void *)nl_local_13);
    return nl_local_17;
}

static nl_type_10 nl_fn_10(nl_type_10 *const nl_local_19, const nl_type_14 nl_local_20)
{
    (void)nl_local_19;
    (void)nl_local_20;
    nl_type_10 nl_result_5 = {.tag = 2, .variant_2 = nl_local_20};
    const nl_type_10 nl_incoming_2 = nl_result_5;
    const nl_type_10 nl_replace_old_2 = *nl_local_19;
    *nl_local_19 = nl_incoming_2;
    return nl_replace_old_2;
}

static void nl_fn_12(void)
{
    _Static_assert(sizeof(nl_type_11) == 40 && _Alignof(nl_type_11) == 8 && _Alignof(max_align_t) >= 8, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(nl_type_11));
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
            nl_type_13 nl_result_19 = {.tag = 1};
            const nl_type_13 nl_member_20 = nl_result_19;
            nl_type_13 nl_result_21 = {.tag = 1};
            const nl_type_13 nl_member_22 = nl_result_21;
            const uint8_t nl_member_24 = 17;
            const nl_type_11 nl_product_18 = { .f0 = nl_member_20, .f1 = nl_member_22, .f2 = nl_member_24, };
            *(nl_type_11 *)nl_local_4 = nl_product_18;
            nl_loan_result_14 = nl_local_4;
        }
        const uintptr_t nl_local_7 = nl_loan_result_14;
        (void)nl_local_7;
        const uintptr_t nl_member_30 = nl_local_7;
        const uintptr_t nl_member_32 = nl_local_2;
        const uint8_t nl_member_34 = nl_local_5;
        const nl_type_14 nl_product_28 = { .f0 = nl_member_30, .f1 = nl_member_32, .f2 = nl_member_34, };
        const nl_type_14 nl_local_8 = nl_product_28;
        (void)nl_local_8;
        nl_type_10 nl_result_38 = {.tag = 2, .variant_2 = nl_local_8};
        nl_type_10 nl_local_9 = nl_result_38;
        (void)nl_local_9;
        _Static_assert(sizeof(nl_type_11) == 40 && _Alignof(nl_type_11) == 8 && _Alignof(max_align_t) >= 8, "grant layout");
        const uintptr_t nl_grant_42 = (uintptr_t)nl_allocate_one(sizeof(nl_type_11));
        if (!nl_grant_42) {
            const nl_type_10 nl_matched_3_4 = nl_local_9;
            uint8_t nl_match_value_3_4;
            switch (nl_matched_3_4.tag) {
            case 1: {
                nl_match_value_3_4 = 0;
                break;
            }
            case 2: {
                const nl_type_14 nl_local_10 = nl_matched_3_4.variant_2;
                (void)nl_local_10;
                const nl_type_14 nl_actual_2_0 = nl_local_10;
                const uint8_t nl_call_2 = nl_fn_11(nl_actual_2_0);
                nl_match_value_3_4 = nl_call_2;
                break;
            }
            default: abort();
            }
            const uint8_t nl_local_21 = nl_match_value_3_4;
            (void)nl_local_21;
            const uint8_t nl_int_12_0 = nl_local_21;
            const uint8_t nl_int_12_1 = 17;
            const _Bool nl_binary_12 = (_Bool)((uintmax_t)nl_int_12_0 == (uintmax_t)nl_int_12_1);
            if (!(nl_binary_12)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
        } else {
            const nl_grant_bundle nl_local_10 = {nl_grant_42, nl_grant_42};
            (void)nl_local_10;
            const nl_grant_bundle nl_pattern_4 = nl_local_10;
            const uintptr_t nl_local_11 = nl_pattern_4.f0;
            (void)nl_local_11;
            const uintptr_t nl_local_12 = nl_pattern_4.f1;
            (void)nl_local_12;
            const uintptr_t nl_local_13 = nl_local_12;
            (void)nl_local_13;
            const uint8_t nl_local_14 = 0;
            (void)nl_local_14;
            uintptr_t nl_loan_result_14;
            {
                nl_type_13 nl_result_19 = {.tag = 1};
                const nl_type_13 nl_member_20 = nl_result_19;
                nl_type_13 nl_result_21 = {.tag = 1};
                const nl_type_13 nl_member_22 = nl_result_21;
                const uint8_t nl_member_24 = 23;
                const nl_type_11 nl_product_18 = { .f0 = nl_member_20, .f1 = nl_member_22, .f2 = nl_member_24, };
                *(nl_type_11 *)nl_local_13 = nl_product_18;
                nl_loan_result_14 = nl_local_13;
            }
            const uintptr_t nl_local_16 = nl_loan_result_14;
            (void)nl_local_16;
            const uintptr_t nl_member_30 = nl_local_16;
            const uintptr_t nl_member_32 = nl_local_11;
            const uint8_t nl_member_34 = nl_local_14;
            const nl_type_14 nl_product_28 = { .f0 = nl_member_30, .f1 = nl_member_32, .f2 = nl_member_34, };
            const nl_type_14 nl_local_17 = nl_product_28;
            (void)nl_local_17;
            nl_type_10 nl_loan_result_37;
            {
                nl_type_10 *const nl_local_18 = &nl_local_9;
                (void)nl_local_18;
                nl_type_10 *const nl_actual_39_0 = nl_local_18;
                const nl_type_14 nl_actual_39_1 = nl_local_17;
                const nl_type_10 nl_call_39 = nl_fn_10(nl_actual_39_0, nl_actual_39_1);
                nl_loan_result_37 = nl_call_39;
            }
            const nl_type_10 nl_local_21 = nl_loan_result_37;
            (void)nl_local_21;
            const nl_type_10 nl_matched_3_45 = nl_local_21;
            uint8_t nl_match_value_3_45;
            switch (nl_matched_3_45.tag) {
            case 1: {
                nl_match_value_3_45 = 0;
                break;
            }
            case 2: {
                const nl_type_14 nl_local_22 = nl_matched_3_45.variant_2;
                (void)nl_local_22;
                const nl_type_14 nl_actual_2_0 = nl_local_22;
                const uint8_t nl_call_2 = nl_fn_11(nl_actual_2_0);
                nl_match_value_3_45 = nl_call_2;
                break;
            }
            default: abort();
            }
            const uint8_t nl_local_33 = nl_match_value_3_45;
            (void)nl_local_33;
            const nl_type_10 nl_matched_3_52 = nl_local_9;
            uint8_t nl_match_value_3_52;
            switch (nl_matched_3_52.tag) {
            case 1: {
                nl_match_value_3_52 = 0;
                break;
            }
            case 2: {
                const nl_type_14 nl_local_34 = nl_matched_3_52.variant_2;
                (void)nl_local_34;
                const nl_type_14 nl_actual_2_0 = nl_local_34;
                const uint8_t nl_call_2 = nl_fn_11(nl_actual_2_0);
                nl_match_value_3_52 = nl_call_2;
                break;
            }
            default: abort();
            }
            const uint8_t nl_local_45 = nl_match_value_3_52;
            (void)nl_local_45;
            const uint8_t nl_int_60_0 = nl_local_33;
            const uint8_t nl_int_60_1 = 17;
            const _Bool nl_binary_60 = (_Bool)((uintmax_t)nl_int_60_0 == (uintmax_t)nl_int_60_1);
            _Bool nl_if_value_3_61;
            if (nl_binary_60) {
                const uint8_t nl_int_4_0 = nl_local_45;
                const uint8_t nl_int_4_1 = 23;
                const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
                nl_if_value_3_61 = nl_binary_4;
            } else {
                nl_if_value_3_61 = 0;
            }
            if (!(nl_if_value_3_61)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
        }
    }
    return;
}

int main(void)
{
    nl_fn_12();
    return 0;
}
