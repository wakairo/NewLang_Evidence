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
typedef struct { uint8_t f0; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
static void nl_fn_11(const nl_type_10 *const nl_local_19, nl_type_10 *const nl_local_20);
static void nl_fn_10(void);

static void nl_fn_11(const nl_type_10 *const nl_local_19, nl_type_10 *const nl_local_20)
{
    (void)nl_local_19;
    (void)nl_local_20;
    const nl_type_10 nl_read_3 = *nl_local_19;
    const nl_type_10 nl_local_21 = nl_read_3;
    (void)nl_local_21;
    const uint8_t nl_local_22 = nl_local_21.f0;
    (void)nl_local_22;
    const uint8_t nl_int_11_0 = nl_local_22;
    const uint8_t nl_int_11_1 = 255;
    const _Bool nl_binary_11 = (_Bool)((uintmax_t)nl_int_11_0 < (uintmax_t)nl_int_11_1);
    if (nl_binary_11) {
        const uint8_t nl_int_7_0 = nl_local_22;
        const uint8_t nl_int_7_1 = 1;
        const uint8_t nl_binary_7 = (uint8_t)((uintmax_t)nl_int_7_0 + (uintmax_t)nl_int_7_1);
        const uint8_t nl_member_8 = nl_binary_7;
        const nl_type_10 nl_product_4 = { .f0 = nl_member_8, };
        const nl_type_10 nl_incoming_2 = nl_product_4;
        *nl_local_20 = nl_incoming_2;
    } else {
        const nl_type_10 nl_incoming_2 = nl_local_21;
        *nl_local_20 = nl_incoming_2;
    }
    return;
}

static void nl_fn_10(void)
{
    _Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(nl_type_10));
    if (!nl_grant_3) {
    } else {
        const nl_grant_bundle nl_local_1 = {nl_grant_3, nl_grant_3};
        (void)nl_local_1;
        _Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
        const uintptr_t nl_grant_4 = (uintptr_t)nl_allocate_one(sizeof(nl_type_10));
        if (!nl_grant_4) {
            const nl_grant_bundle nl_pattern_4 = nl_local_1;
            const uintptr_t nl_local_2 = nl_pattern_4.f0;
            (void)nl_local_2;
            const uintptr_t nl_local_3 = nl_pattern_4.f1;
            (void)nl_local_3;
            nl_release_one((void *)nl_local_2);
        } else {
            const nl_grant_bundle nl_local_2 = {nl_grant_4, nl_grant_4};
            (void)nl_local_2;
            const nl_grant_bundle nl_pattern_4 = nl_local_1;
            const uintptr_t nl_local_3 = nl_pattern_4.f0;
            (void)nl_local_3;
            const uintptr_t nl_local_4 = nl_pattern_4.f1;
            (void)nl_local_4;
            const nl_grant_bundle nl_pattern_8 = nl_local_2;
            const uintptr_t nl_local_5 = nl_pattern_8.f0;
            (void)nl_local_5;
            const uintptr_t nl_local_6 = nl_pattern_8.f1;
            (void)nl_local_6;
            const uintptr_t nl_local_7 = nl_local_4;
            (void)nl_local_7;
            const uintptr_t nl_local_8 = nl_local_6;
            (void)nl_local_8;
            const uint8_t nl_local_9 = 0;
            (void)nl_local_9;
            const uint8_t nl_local_10 = 0;
            (void)nl_local_10;
            uintptr_t nl_loan_result_25;
            {
                const uint8_t nl_member_31 = 5;
                const nl_type_10 nl_product_29 = { .f0 = nl_member_31, };
                *(nl_type_10 *)nl_local_7 = nl_product_29;
                nl_loan_result_25 = nl_local_7;
            }
            const uintptr_t nl_local_12 = nl_loan_result_25;
            (void)nl_local_12;
            uintptr_t nl_loan_result_35;
            {
                const uint8_t nl_member_41 = 0;
                const nl_type_10 nl_product_39 = { .f0 = nl_member_41, };
                *(nl_type_10 *)nl_local_8 = nl_product_39;
                nl_loan_result_35 = nl_local_8;
            }
            const uintptr_t nl_local_14 = nl_loan_result_35;
            (void)nl_local_14;
            _Bool nl_loop_value_47;
            _Bool nl_loop_carry_47 = ((_Bool)1);
            uint8_t nl_loop_carry_47_1 = 0;
            for (;;) {
                const _Bool nl_local_15 = nl_loop_carry_47;
                (void)nl_local_15;
                const uint8_t nl_local_16 = nl_loop_carry_47_1;
                (void)nl_local_16;
                const uint8_t nl_int_4_0 = nl_local_16;
                const uint8_t nl_int_4_1 = 3;
                const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 < (uintmax_t)nl_int_4_1);
                if (nl_binary_4) {
                    {
                        {
                            if (nl_local_15) {
                                const nl_type_10 *const nl_grant_ref_5 = (const nl_type_10 *)nl_local_12;
                                const nl_type_10 *const nl_actual_2_0 = nl_grant_ref_5;
                                nl_type_10 *const nl_grant_ref_8 = (nl_type_10 *)nl_local_14;
                                nl_type_10 *const nl_actual_2_1 = nl_grant_ref_8;
                                nl_fn_11(nl_actual_2_0, nl_actual_2_1);
                            } else {
                                const nl_type_10 *const nl_grant_ref_5 = (const nl_type_10 *)nl_local_14;
                                const nl_type_10 *const nl_actual_2_0 = nl_grant_ref_5;
                                nl_type_10 *const nl_grant_ref_8 = (nl_type_10 *)nl_local_12;
                                nl_type_10 *const nl_actual_2_1 = nl_grant_ref_8;
                                nl_fn_11(nl_actual_2_0, nl_actual_2_1);
                            }
                        }
                    }
                    const _Bool nl_binary_10 = !nl_local_15;
                    const _Bool nl_loop_next_14_0 = nl_binary_10;
                    const uint8_t nl_int_13_0 = nl_local_16;
                    const uint8_t nl_int_13_1 = 1;
                    const uint8_t nl_binary_13 = (uint8_t)((uintmax_t)nl_int_13_0 + (uintmax_t)nl_int_13_1);
                    const uint8_t nl_loop_next_14_1 = nl_binary_13;
                    nl_loop_carry_47 = nl_loop_next_14_0;
                    nl_loop_carry_47_1 = nl_loop_next_14_1;
                    continue;
                } else {
                    nl_loop_value_47 = nl_local_15;
                    break;
                }
            }
            const _Bool nl_local_15 = nl_loop_value_47;
            (void)nl_local_15;
            nl_type_10 nl_if_value_3_51;
            if (nl_local_15) {
                nl_type_10 nl_loan_result_2;
                {
                    const nl_type_10 *const nl_grant_ref_6 = (const nl_type_10 *)nl_local_12;
                    const nl_type_10 nl_read_7 = *nl_grant_ref_6;
                    nl_loan_result_2 = nl_read_7;
                }
                nl_if_value_3_51 = nl_loan_result_2;
            } else {
                nl_type_10 nl_loan_result_2;
                {
                    const nl_type_10 *const nl_grant_ref_6 = (const nl_type_10 *)nl_local_14;
                    const nl_type_10 nl_read_7 = *nl_grant_ref_6;
                    nl_loan_result_2 = nl_read_7;
                }
                nl_if_value_3_51 = nl_loan_result_2;
            }
            const nl_type_10 nl_local_16 = nl_if_value_3_51;
            (void)nl_local_16;
            uintptr_t nl_loan_result_54;
            {
                nl_loan_result_54 = nl_local_12;
            }
            const uintptr_t nl_local_18 = nl_loan_result_54;
            (void)nl_local_18;
            uintptr_t nl_loan_result_61;
            {
                nl_loan_result_61 = nl_local_14;
            }
            const uintptr_t nl_local_20 = nl_loan_result_61;
            (void)nl_local_20;
            nl_release_one((void *)nl_local_3);
            nl_release_one((void *)nl_local_5);
            const uint8_t nl_local_21 = nl_local_16.f0;
            (void)nl_local_21;
            const uint8_t nl_int_89_0 = nl_local_21;
            const uint8_t nl_int_89_1 = 8;
            const _Bool nl_binary_89 = (_Bool)((uintmax_t)nl_int_89_0 == (uintmax_t)nl_int_89_1);
            if (!(nl_binary_89)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
        }
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
