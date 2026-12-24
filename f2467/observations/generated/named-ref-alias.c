#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
_Static_assert(UINT16_MAX == 65535 && sizeof(uint16_t) == 2 && _Alignof(uint16_t) == 2, "NewLang requires the checked u16 target layout");
#include <stddef.h>
typedef struct { uintptr_t f0, f1; } nl_grant_bundle;
/* Preserve actual allocator outcomes through host optimization. */
static void *(*volatile nl_allocate_one)(size_t) = malloc;
static void (*volatile nl_release_one)(void *) = free;
typedef struct { uint8_t f0; uint16_t f1; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 4 && _Alignof(nl_type_12) == 2, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 2, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { uint8_t variant_1; }; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 2 && _Alignof(nl_type_11) == 1 && offsetof(nl_type_11, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_11, variant_1) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
static nl_type_11 nl_fn_11(const nl_type_11 nl_local_8);
static void nl_fn_10(void);

static nl_type_11 nl_fn_11(const nl_type_11 nl_local_8)
{
    (void)nl_local_8;
    const nl_type_11 nl_local_9 = nl_local_8;
    (void)nl_local_9;
    return nl_local_9;
}

static void nl_fn_10(void)
{
    _Static_assert(sizeof(nl_type_12) == 4 && _Alignof(nl_type_12) == 2 && _Alignof(max_align_t) >= 2, "grant layout");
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
            const uint8_t nl_member_20 = 29;
            const uint16_t nl_member_22 = ((uint16_t)UINT16_C(415));
            const nl_type_12 nl_product_18 = { .f0 = nl_member_20, .f1 = nl_member_22, };
            *(nl_type_12 *)nl_local_4 = nl_product_18;
            nl_loan_result_14 = nl_local_4;
        }
        const uintptr_t nl_local_7 = nl_loan_result_14;
        (void)nl_local_7;
        nl_type_11 nl_result_28 = {.tag = 1, .variant_1 = nl_local_5};
        const nl_type_11 nl_actual_26_0 = nl_result_28;
        const nl_type_11 nl_call_26 = nl_fn_11(nl_actual_26_0);
        const nl_type_11 nl_local_10 = nl_call_26;
        (void)nl_local_10;
        uint16_t nl_loan_result_31;
        {
            const nl_type_11 *const nl_local_11 = &nl_local_10;
            (void)nl_local_11;
            const nl_type_11 *const nl_matched_3_34 = nl_local_11;
            uint16_t nl_match_value_3_34;
            switch (nl_matched_3_34->tag) {
            case 1: {
                const uint8_t nl_local_12 = 0;
                (void)nl_local_12;
                const uint8_t nl_local_13 = 0;
                (void)nl_local_13;
                const nl_type_12 *const nl_grant_ref_7 = (const nl_type_12 *)nl_local_7;
                const nl_type_12 *const nl_local_14 = nl_grant_ref_7;
                (void)nl_local_14;
                const uint16_t *const nl_field_ref_11 = &(nl_local_14->f1);
                const uint16_t nl_read_12 = *nl_field_ref_11;
                nl_match_value_3_34 = nl_read_12;
                break;
            }
            default: abort();
            }
            nl_loan_result_31 = nl_match_value_3_34;
        }
        const uint16_t nl_local_15 = nl_loan_result_31;
        (void)nl_local_15;
        const uint16_t nl_int_51_0 = nl_local_15;
        const uint16_t nl_int_51_1 = ((uint16_t)UINT16_C(415));
        const _Bool nl_binary_51 = (_Bool)((uintmax_t)nl_int_51_0 == (uintmax_t)nl_int_51_1);
        if (!(nl_binary_51)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        const nl_type_11 nl_matched_2_55 = nl_local_10;
        switch (nl_matched_2_55.tag) {
        case 1: {
            const uint8_t nl_local_16 = nl_matched_2_55.variant_1;
            (void)nl_local_16;
            uint16_t nl_loan_result_2;
            {
                const nl_type_12 *const nl_grant_ref_6 = (const nl_type_12 *)nl_local_7;
                const nl_type_12 *const nl_local_18 = nl_grant_ref_6;
                (void)nl_local_18;
                const uint16_t *const nl_field_ref_10 = &(nl_local_18->f1);
                const uint16_t nl_read_11 = *nl_field_ref_10;
                nl_loan_result_2 = nl_read_11;
            }
            const uint16_t nl_local_19 = nl_loan_result_2;
            (void)nl_local_19;
            const uint16_t nl_int_16_0 = nl_local_19;
            const uint16_t nl_int_16_1 = nl_local_15;
            const _Bool nl_binary_16 = (_Bool)((uintmax_t)nl_int_16_0 == (uintmax_t)nl_int_16_1);
            if (!(nl_binary_16)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            uintptr_t nl_loan_result_19;
            {
                nl_loan_result_19 = nl_local_7;
            }
            const uintptr_t nl_local_21 = nl_loan_result_19;
            (void)nl_local_21;
            nl_release_one((void *)nl_local_2);
            break;
        }
        default: abort();
        }
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
