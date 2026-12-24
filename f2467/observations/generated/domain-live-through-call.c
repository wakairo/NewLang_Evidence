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
typedef struct { uint8_t tag; union { uint8_t variant_1; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_1) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
static nl_type_10 nl_fn_11(const nl_type_10 nl_local_9);
static void nl_fn_10(void);

static nl_type_10 nl_fn_11(const nl_type_10 nl_local_9)
{
    (void)nl_local_9;
    const nl_type_10 nl_local_10 = nl_local_9;
    (void)nl_local_10;
    return nl_local_10;
}

static void nl_fn_10(void)
{
    _Static_assert(sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(uint8_t));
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
            *(uint8_t *)nl_local_4 = 83;
            nl_loan_result_14 = nl_local_4;
        }
        const uintptr_t nl_local_7 = nl_loan_result_14;
        (void)nl_local_7;
        nl_type_10 nl_result_23 = {.tag = 1, .variant_1 = nl_local_5};
        const nl_type_10 nl_local_8 = nl_result_23;
        (void)nl_local_8;
        const nl_type_10 nl_actual_26_0 = nl_local_8;
        const nl_type_10 nl_call_26 = nl_fn_11(nl_actual_26_0);
        const nl_type_10 nl_local_11 = nl_call_26;
        (void)nl_local_11;
        {
            const nl_type_10 *const nl_local_12 = &nl_local_11;
            (void)nl_local_12;
            const nl_type_10 *const nl_matched_3_33 = nl_local_12;
            switch (nl_matched_3_33->tag) {
            case 1: {
                break;
            }
            default: abort();
            }
        }
        const nl_type_10 nl_matched_2_38 = nl_local_11;
        switch (nl_matched_2_38.tag) {
        case 1: {
            const uint8_t nl_local_13 = nl_matched_2_38.variant_1;
            (void)nl_local_13;
            uint8_t nl_loan_result_2;
            {
                const uint8_t *const nl_grant_ref_6 = (const uint8_t *)nl_local_7;
                const uint8_t *const nl_local_15 = nl_grant_ref_6;
                (void)nl_local_15;
                const uint8_t nl_read_10 = *nl_local_15;
                nl_loan_result_2 = nl_read_10;
            }
            const uint8_t nl_local_16 = nl_loan_result_2;
            (void)nl_local_16;
            const uint8_t nl_int_15_0 = nl_local_16;
            const uint8_t nl_int_15_1 = 83;
            const _Bool nl_binary_15 = (_Bool)((uintmax_t)nl_int_15_0 == (uintmax_t)nl_int_15_1);
            if (!(nl_binary_15)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            uintptr_t nl_loan_result_18;
            {
                nl_loan_result_18 = nl_local_7;
            }
            const uintptr_t nl_local_18 = nl_loan_result_18;
            (void)nl_local_18;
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
