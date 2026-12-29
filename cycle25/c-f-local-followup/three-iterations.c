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
typedef struct { uintptr_t f0, f1; } nl_grant_bundle;
/* Preserve actual allocator outcomes through host optimization. */
static void *(*volatile nl_allocate_one)(size_t) = malloc;
static void (*volatile nl_release_one)(void *) = free;
typedef struct { uint8_t f0; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
typedef struct { uintptr_t f0; uintptr_t f1; uint8_t f2; uintptr_t f3; uintptr_t f4; uint8_t f5; size_t f6; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 56 && _Alignof(nl_type_12) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f2) == 16, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f3) == 24, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f4) == 32, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f5) == 40, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f6) == 48, "NewLang nominal field layout");
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    _Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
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
        _Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
        const uintptr_t nl_grant_8 = (uintptr_t)nl_allocate_one(sizeof(nl_type_10));
        if (!nl_grant_8) {
            nl_release_one((void *)nl_local_2);
        } else {
            const nl_grant_bundle nl_local_4 = {nl_grant_8, nl_grant_8};
            (void)nl_local_4;
            const nl_grant_bundle nl_pattern_4 = nl_local_4;
            const uintptr_t nl_local_5 = nl_pattern_4.f0;
            (void)nl_local_5;
            const uintptr_t nl_local_6 = nl_pattern_4.f1;
            (void)nl_local_6;
            const uintptr_t nl_local_7 = nl_local_3;
            (void)nl_local_7;
            const uintptr_t nl_local_8 = nl_local_6;
            (void)nl_local_8;
            const uint8_t nl_local_9 = 0;
            (void)nl_local_9;
            const uint8_t nl_local_10 = 0;
            (void)nl_local_10;
            uintptr_t nl_loan_result_21;
            {
                const uint8_t nl_member_27 = 17;
                const nl_type_10 nl_product_25 = { .f0 = nl_member_27, };
                *(nl_type_10 *)nl_local_7 = nl_product_25;
                nl_loan_result_21 = nl_local_7;
            }
            const uintptr_t nl_local_12 = nl_loan_result_21;
            (void)nl_local_12;
            uintptr_t nl_loan_result_31;
            {
                const uint8_t nl_member_37 = 23;
                const nl_type_10 nl_product_35 = { .f0 = nl_member_37, };
                *(nl_type_10 *)nl_local_8 = nl_product_35;
                nl_loan_result_31 = nl_local_8;
            }
            const uintptr_t nl_local_14 = nl_loan_result_31;
            (void)nl_local_14;
            const uintptr_t nl_member_43 = nl_local_12;
            const uintptr_t nl_member_45 = nl_local_2;
            const uint8_t nl_member_47 = nl_local_9;
            const uintptr_t nl_member_49 = nl_local_14;
            const uintptr_t nl_member_51 = nl_local_5;
            const uint8_t nl_member_53 = nl_local_10;
            const size_t nl_member_55 = ((size_t)UINTMAX_C(0));
            const nl_type_12 nl_product_41 = { .f0 = nl_member_43, .f1 = nl_member_45, .f2 = nl_member_47, .f3 = nl_member_49, .f4 = nl_member_51, .f5 = nl_member_53, .f6 = nl_member_55, };
            const nl_type_12 nl_local_15 = nl_product_41;
            (void)nl_local_15;
            nl_type_12 nl_loop_value_59;
            nl_type_12 nl_loop_carry_59 = nl_local_15;
            for (;;) {
                const nl_type_12 nl_local_16 = nl_loop_carry_59;
                (void)nl_local_16;
                const nl_type_12 nl_pattern_3 = nl_local_16;
                const uintptr_t nl_local_17 = nl_pattern_3.f0;
                (void)nl_local_17;
                const uintptr_t nl_local_18 = nl_pattern_3.f1;
                (void)nl_local_18;
                const uint8_t nl_local_19 = nl_pattern_3.f2;
                (void)nl_local_19;
                const uintptr_t nl_local_20 = nl_pattern_3.f3;
                (void)nl_local_20;
                const uintptr_t nl_local_21 = nl_pattern_3.f4;
                (void)nl_local_21;
                const uint8_t nl_local_22 = nl_pattern_3.f5;
                (void)nl_local_22;
                const size_t nl_local_23 = nl_pattern_3.f6;
                (void)nl_local_23;
                const _Bool nl_binary_13 = nl_local_23 < ((size_t)UINTMAX_C(3));
                if (nl_binary_13) {
                    const uintptr_t nl_member_4 = nl_local_17;
                    const uintptr_t nl_member_6 = nl_local_18;
                    const uint8_t nl_member_8 = nl_local_19;
                    const uintptr_t nl_member_10 = nl_local_20;
                    const uintptr_t nl_member_12 = nl_local_21;
                    const uint8_t nl_member_14 = nl_local_22;
                    const size_t nl_int_17_0 = nl_local_23;
                    const size_t nl_int_17_1 = ((size_t)UINTMAX_C(1));
                    const size_t nl_binary_17 = (size_t)((uintmax_t)nl_int_17_0 + (uintmax_t)nl_int_17_1);
                    const size_t nl_member_18 = nl_binary_17;
                    const nl_type_12 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, .f2 = nl_member_8, .f3 = nl_member_10, .f4 = nl_member_12, .f5 = nl_member_14, .f6 = nl_member_18, };
                    const nl_type_12 nl_loop_next_19_0 = nl_product_2;
                    nl_loop_carry_59 = nl_loop_next_19_0;
                    continue;
                } else {
                    const uintptr_t nl_member_4 = nl_local_17;
                    const uintptr_t nl_member_6 = nl_local_18;
                    const uint8_t nl_member_8 = nl_local_19;
                    const uintptr_t nl_member_10 = nl_local_20;
                    const uintptr_t nl_member_12 = nl_local_21;
                    const uint8_t nl_member_14 = nl_local_22;
                    const size_t nl_member_16 = nl_local_23;
                    const nl_type_12 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, .f2 = nl_member_8, .f3 = nl_member_10, .f4 = nl_member_12, .f5 = nl_member_14, .f6 = nl_member_16, };
                    nl_loop_value_59 = nl_product_2;
                    break;
                }
            }
            const nl_type_12 nl_local_16 = nl_loop_value_59;
            (void)nl_local_16;
            const nl_type_12 nl_pattern_63 = nl_local_16;
            const uintptr_t nl_local_17 = nl_pattern_63.f0;
            (void)nl_local_17;
            const uintptr_t nl_local_18 = nl_pattern_63.f1;
            (void)nl_local_18;
            const uint8_t nl_local_19 = nl_pattern_63.f2;
            (void)nl_local_19;
            const uintptr_t nl_local_20 = nl_pattern_63.f3;
            (void)nl_local_20;
            const uintptr_t nl_local_21 = nl_pattern_63.f4;
            (void)nl_local_21;
            const uint8_t nl_local_22 = nl_pattern_63.f5;
            (void)nl_local_22;
            const size_t nl_local_23 = nl_pattern_63.f6;
            (void)nl_local_23;
            uint8_t nl_loan_result_71;
            {
                const nl_type_10 *const nl_grant_ref_75 = (const nl_type_10 *)nl_local_17;
                const nl_type_10 *const nl_local_25 = nl_grant_ref_75;
                (void)nl_local_25;
                const uint8_t *const nl_field_ref_79 = &(nl_local_25->f0);
                const uint8_t nl_read_80 = *nl_field_ref_79;
                nl_loan_result_71 = nl_read_80;
            }
            const uint8_t nl_local_26 = nl_loan_result_71;
            (void)nl_local_26;
            uint8_t nl_loan_result_83;
            {
                const nl_type_10 *const nl_grant_ref_87 = (const nl_type_10 *)nl_local_20;
                const nl_type_10 *const nl_local_28 = nl_grant_ref_87;
                (void)nl_local_28;
                const uint8_t *const nl_field_ref_91 = &(nl_local_28->f0);
                const uint8_t nl_read_92 = *nl_field_ref_91;
                nl_loan_result_83 = nl_read_92;
            }
            const uint8_t nl_local_29 = nl_loan_result_83;
            (void)nl_local_29;
            const uint8_t nl_int_97_0 = nl_local_26;
            const uint8_t nl_int_97_1 = 17;
            const _Bool nl_binary_97 = (_Bool)((uintmax_t)nl_int_97_0 == (uintmax_t)nl_int_97_1);
            _Bool nl_if_value_3_98;
            if (nl_binary_97) {
                const uint8_t nl_int_4_0 = nl_local_29;
                const uint8_t nl_int_4_1 = 23;
                const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
                _Bool nl_if_value_4_5;
                if (nl_binary_4) {
                    const _Bool nl_binary_4 = nl_local_23 == ((size_t)UINTMAX_C(3));
                    nl_if_value_4_5 = nl_binary_4;
                } else {
                    nl_if_value_4_5 = 0;
                }
                nl_if_value_3_98 = nl_if_value_4_5;
            } else {
                nl_if_value_3_98 = 0;
            }
            if (!(nl_if_value_3_98)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            uintptr_t nl_loan_result_101;
            {
                nl_loan_result_101 = nl_local_17;
            }
            const uintptr_t nl_local_31 = nl_loan_result_101;
            (void)nl_local_31;
            uintptr_t nl_loan_result_108;
            {
                nl_loan_result_108 = nl_local_20;
            }
            const uintptr_t nl_local_33 = nl_loan_result_108;
            (void)nl_local_33;
            const uintptr_t nl_local_34 = nl_local_31;
            (void)nl_local_34;
            const uintptr_t nl_local_35 = nl_local_33;
            (void)nl_local_35;
            nl_release_one((void *)nl_local_21);
            nl_release_one((void *)nl_local_18);
        }
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
