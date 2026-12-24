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
typedef struct { uint8_t f0; nl_type_13 f1; uint8_t f2; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 32 && _Alignof(nl_type_11) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f2) == 24, "NewLang nominal field layout");
typedef struct { uint8_t tag; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    nl_type_10 nl_match_value_1_3;
    _Static_assert(sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(uint8_t));
    if (!nl_grant_3) {
        nl_type_10 nl_result_3 = {.tag = 2};
        nl_match_value_1_3 = nl_result_3;
    } else {
        const nl_grant_bundle nl_local_1 = {nl_grant_3, nl_grant_3};
        (void)nl_local_1;
        const nl_grant_bundle nl_pattern_4 = nl_local_1;
        const uintptr_t nl_local_2 = nl_pattern_4.f0;
        (void)nl_local_2;
        const uintptr_t nl_local_3 = nl_pattern_4.f1;
        (void)nl_local_3;
        nl_release_one((void *)nl_local_2);
        nl_type_10 nl_result_11 = {.tag = 1};
        nl_match_value_1_3 = nl_result_11;
    }
    const nl_type_10 nl_local_1 = nl_match_value_1_3;
    (void)nl_local_1;
    const nl_type_10 nl_matched_1_7 = nl_local_1;
    _Bool nl_match_value_1_7;
    switch (nl_matched_1_7.tag) {
    case 1: {
        nl_match_value_1_7 = ((_Bool)1);
        break;
    }
    case 2: {
        nl_match_value_1_7 = ((_Bool)0);
        break;
    }
    default: abort();
    }
    const _Bool nl_local_2 = nl_match_value_1_7;
    (void)nl_local_2;
    const uint8_t nl_local_3 = 0;
    (void)nl_local_3;
    _Static_assert(sizeof(nl_type_11) == 32 && _Alignof(nl_type_11) == 8 && _Alignof(max_align_t) >= 8, "grant layout");
    const uintptr_t nl_grant_14 = (uintptr_t)nl_allocate_one(sizeof(nl_type_11));
    if (!nl_grant_14) {
    } else {
        const nl_grant_bundle nl_local_4 = {nl_grant_14, nl_grant_14};
        (void)nl_local_4;
        const nl_grant_bundle nl_pattern_4 = nl_local_4;
        const uintptr_t nl_local_5 = nl_pattern_4.f0;
        (void)nl_local_5;
        const uintptr_t nl_local_6 = nl_pattern_4.f1;
        (void)nl_local_6;
        const uintptr_t nl_local_7 = nl_local_5;
        (void)nl_local_7;
        const uintptr_t nl_local_8 = nl_local_6;
        (void)nl_local_8;
        uintptr_t nl_loan_result_14;
        {
            const uint8_t nl_member_20 = 61;
            nl_type_13 nl_result_21 = {.tag = 1};
            const nl_type_13 nl_member_22 = nl_result_21;
            const uint8_t nl_member_24 = 0;
            const nl_type_11 nl_product_18 = { .f0 = nl_member_20, .f1 = nl_member_22, .f2 = nl_member_24, };
            *(nl_type_11 *)nl_local_8 = nl_product_18;
            nl_loan_result_14 = nl_local_8;
        }
        const uintptr_t nl_local_10 = nl_loan_result_14;
        (void)nl_local_10;
        _Static_assert(sizeof(nl_type_11) == 32 && _Alignof(nl_type_11) == 8 && _Alignof(max_align_t) >= 8, "grant layout");
        const uintptr_t nl_grant_29 = (uintptr_t)nl_allocate_one(sizeof(nl_type_11));
        if (!nl_grant_29) {
        } else {
            const nl_grant_bundle nl_local_11 = {nl_grant_29, nl_grant_29};
            (void)nl_local_11;
            const nl_grant_bundle nl_pattern_4 = nl_local_11;
            const uintptr_t nl_local_12 = nl_pattern_4.f0;
            (void)nl_local_12;
            const uintptr_t nl_local_13 = nl_pattern_4.f1;
            (void)nl_local_13;
            const uintptr_t nl_local_14 = nl_local_13;
            (void)nl_local_14;
            uintptr_t nl_loan_result_11;
            {
                const uint8_t nl_member_17 = 173;
                nl_type_13 nl_result_19 = {.tag = 2, .some = nl_local_10};
                const nl_type_13 nl_member_20 = nl_result_19;
                const uint8_t nl_member_22 = 0;
                const nl_type_11 nl_product_15 = { .f0 = nl_member_17, .f1 = nl_member_20, .f2 = nl_member_22, };
                *(nl_type_11 *)nl_local_14 = nl_product_15;
                nl_loan_result_11 = nl_local_14;
            }
            const uintptr_t nl_local_16 = nl_loan_result_11;
            (void)nl_local_16;
            nl_type_13 nl_if_value_3_27;
            if (nl_local_2) {
                nl_type_13 nl_loan_result_2;
                {
                    const nl_type_11 *const nl_grant_ref_6 = (const nl_type_11 *)nl_local_16;
                    const nl_type_11 *const nl_local_18 = nl_grant_ref_6;
                    (void)nl_local_18;
                    const nl_type_13 *const nl_field_ref_10 = &(nl_local_18->f1);
                    const nl_type_13 nl_read_11 = *nl_field_ref_10;
                    nl_loan_result_2 = nl_read_11;
                }
                nl_if_value_3_27 = nl_loan_result_2;
            } else {
                nl_type_13 nl_result_3 = {.tag = 2, .some = nl_local_16};
                nl_if_value_3_27 = nl_result_3;
            }
            const nl_type_13 nl_local_17 = nl_if_value_3_27;
            (void)nl_local_17;
            uint8_t nl_loan_result_30;
            {
                const nl_type_13 nl_matched_4_33 = nl_local_17;
                uint8_t nl_match_value_4_33;
                switch (nl_matched_4_33.tag) {
                case 1: {
                    nl_match_value_4_33 = 0;
                    break;
                }
                case 2: {
                    const uintptr_t nl_local_19 = nl_matched_4_33.some;
                    (void)nl_local_19;
                    const nl_type_11 *const nl_grant_ref_4 = (const nl_type_11 *)nl_local_19;
                    const nl_type_11 *const nl_local_20 = nl_grant_ref_4;
                    (void)nl_local_20;
                    const uint8_t *const nl_field_ref_8 = &(nl_local_20->f0);
                    const uint8_t nl_read_9 = *nl_field_ref_8;
                    nl_match_value_4_33 = nl_read_9;
                    break;
                }
                default: abort();
                }
                nl_loan_result_30 = nl_match_value_4_33;
            }
            const uint8_t nl_local_19 = nl_loan_result_30;
            (void)nl_local_19;
            uint8_t nl_if_value_3_37;
            if (nl_local_2) {
                nl_if_value_3_37 = 61;
            } else {
                nl_if_value_3_37 = 173;
            }
            const uint8_t nl_local_20 = nl_if_value_3_37;
            (void)nl_local_20;
            const uint8_t nl_int_42_0 = nl_local_19;
            const uint8_t nl_int_42_1 = nl_local_20;
            const _Bool nl_binary_42 = (_Bool)((uintmax_t)nl_int_42_0 == (uintmax_t)nl_int_42_1);
            if (!(nl_binary_42)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            uintptr_t nl_loan_result_45;
            {
                nl_loan_result_45 = nl_local_16;
            }
            const uintptr_t nl_local_22 = nl_loan_result_45;
            (void)nl_local_22;
            nl_release_one((void *)nl_local_12);
        }
        uintptr_t nl_loan_result_31;
        {
            nl_loan_result_31 = nl_local_10;
        }
        const uintptr_t nl_local_12 = nl_loan_result_31;
        (void)nl_local_12;
        nl_release_one((void *)nl_local_7);
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
