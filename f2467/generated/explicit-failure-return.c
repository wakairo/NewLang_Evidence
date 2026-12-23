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
typedef struct { uint8_t tag; union { uintptr_t some; }; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 16 && _Alignof(nl_type_12) == 8 && offsetof(nl_type_12, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_12, some) == 8 && sizeof(uintptr_t) == 8 && _Alignof(uintptr_t) == 8, "NewLang payload target layout");
typedef struct { uint8_t f0; nl_type_12 f1; nl_type_12 f2; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 40 && _Alignof(nl_type_10) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f2) == 24, "NewLang nominal field layout");
static void nl_fn_12(const uint8_t nl_local_12, const uintptr_t nl_local_13, const uintptr_t nl_local_14);
static void nl_fn_10(const uintptr_t nl_local_9, const uint8_t nl_local_10, const uintptr_t nl_local_11);
static void nl_fn_11(void);

static void nl_fn_12(const uint8_t nl_local_12, const uintptr_t nl_local_13, const uintptr_t nl_local_14)
{
    (void)nl_local_12;
    (void)nl_local_13;
    (void)nl_local_14;
    uintptr_t nl_loan_result_2;
    {
        nl_loan_result_2 = nl_local_13;
    }
    const uintptr_t nl_local_16 = nl_loan_result_2;
    (void)nl_local_16;
    const uintptr_t nl_local_17 = nl_local_16;
    (void)nl_local_17;
    nl_release_one((void *)nl_local_14);
    return;
}

static void nl_fn_10(const uintptr_t nl_local_9, const uint8_t nl_local_10, const uintptr_t nl_local_11)
{
    (void)nl_local_9;
    (void)nl_local_10;
    (void)nl_local_11;
    const uint8_t nl_actual_2_0 = nl_local_10;
    const uintptr_t nl_actual_2_1 = nl_local_11;
    const uintptr_t nl_actual_2_2 = nl_local_9;
    nl_fn_12(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2);
    return;
}

static void nl_fn_11(void)
{
    _Static_assert(sizeof(nl_type_10) == 40 && _Alignof(nl_type_10) == 8 && _Alignof(max_align_t) >= 8, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(nl_type_10));
    if (!nl_grant_3) {
    } else {
        const nl_grant_bundle nl_local_1 = {nl_grant_3, nl_grant_3};
        (void)nl_local_1;
        const nl_grant_bundle nl_pattern_4 = nl_local_1;
        const uintptr_t nl_local_2 = nl_pattern_4.f0;
        (void)nl_local_2;
        const uintptr_t nl_local_3 = nl_pattern_4.f1;
        (void)nl_local_3;
        const uintptr_t nl_local_4 = nl_local_2;
        (void)nl_local_4;
        const uint8_t nl_local_5 = 0;
        (void)nl_local_5;
        const uintptr_t nl_local_6 = nl_local_3;
        (void)nl_local_6;
        uintptr_t nl_loan_result_17;
        {
            const uint8_t nl_member_23 = 31;
            nl_type_12 nl_result_24 = {.tag = 1};
            const nl_type_12 nl_member_25 = nl_result_24;
            nl_type_12 nl_result_26 = {.tag = 1};
            const nl_type_12 nl_member_27 = nl_result_26;
            const nl_type_10 nl_product_21 = { .f0 = nl_member_23, .f1 = nl_member_25, .f2 = nl_member_27, };
            *(nl_type_10 *)nl_local_6 = nl_product_21;
            nl_loan_result_17 = nl_local_6;
        }
        const uintptr_t nl_local_8 = nl_loan_result_17;
        (void)nl_local_8;
        _Static_assert(sizeof(nl_type_10) == 40 && _Alignof(nl_type_10) == 8 && _Alignof(max_align_t) >= 8, "grant layout");
        const uintptr_t nl_grant_32 = (uintptr_t)nl_allocate_one(sizeof(nl_type_10));
        if (!nl_grant_32) {
            const uintptr_t nl_actual_3_0 = nl_local_4;
            const uint8_t nl_actual_3_1 = nl_local_5;
            const uintptr_t nl_actual_3_2 = nl_local_8;
            nl_fn_10(nl_actual_3_0, nl_actual_3_1, nl_actual_3_2);
            return;
        } else {
            const nl_grant_bundle nl_local_9 = {nl_grant_32, nl_grant_32};
            (void)nl_local_9;
            const nl_grant_bundle nl_pattern_4 = nl_local_9;
            const uintptr_t nl_local_10 = nl_pattern_4.f0;
            (void)nl_local_10;
            const uintptr_t nl_local_11 = nl_pattern_4.f1;
            (void)nl_local_11;
            const uintptr_t nl_local_12 = nl_local_10;
            (void)nl_local_12;
            const uint8_t nl_local_13 = 0;
            (void)nl_local_13;
            const uintptr_t nl_local_14 = nl_local_11;
            (void)nl_local_14;
            uintptr_t nl_loan_result_17;
            {
                const uint8_t nl_member_23 = 83;
                nl_type_12 nl_result_24 = {.tag = 1};
                const nl_type_12 nl_member_25 = nl_result_24;
                nl_type_12 nl_result_26 = {.tag = 1};
                const nl_type_12 nl_member_27 = nl_result_26;
                const nl_type_10 nl_product_21 = { .f0 = nl_member_23, .f1 = nl_member_25, .f2 = nl_member_27, };
                *(nl_type_10 *)nl_local_14 = nl_product_21;
                nl_loan_result_17 = nl_local_14;
            }
            const uintptr_t nl_local_16 = nl_loan_result_17;
            (void)nl_local_16;
            const uintptr_t nl_actual_31_0 = nl_local_4;
            const uint8_t nl_actual_31_1 = nl_local_5;
            const uintptr_t nl_actual_31_2 = nl_local_8;
            nl_fn_10(nl_actual_31_0, nl_actual_31_1, nl_actual_31_2);
            uint8_t nl_loan_result_36;
            {
                const nl_type_10 *const nl_grant_ref_40 = (const nl_type_10 *)nl_local_16;
                const nl_type_10 *const nl_local_27 = nl_grant_ref_40;
                (void)nl_local_27;
                const uint8_t *const nl_field_ref_44 = &(nl_local_27->f0);
                const uint8_t nl_read_45 = *nl_field_ref_44;
                nl_loan_result_36 = nl_read_45;
            }
            const uint8_t nl_local_28 = nl_loan_result_36;
            (void)nl_local_28;
            const uint8_t nl_int_50_0 = nl_local_28;
            const uint8_t nl_int_50_1 = 83;
            const _Bool nl_binary_50 = (_Bool)((uintmax_t)nl_int_50_0 == (uintmax_t)nl_int_50_1);
            if (!(nl_binary_50)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            const uintptr_t nl_actual_53_0 = nl_local_12;
            const uint8_t nl_actual_53_1 = nl_local_13;
            const uintptr_t nl_actual_53_2 = nl_local_16;
            nl_fn_10(nl_actual_53_0, nl_actual_53_1, nl_actual_53_2);
        }
    }
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
