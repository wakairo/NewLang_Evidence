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
typedef struct { size_t f0; uint8_t f1; uintptr_t f2; uintptr_t f3; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 32 && _Alignof(nl_type_12) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f2) == 16, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f3) == 24, "NewLang nominal field layout");
static size_t nl_fn_11(const _Bool nl_local_1, const _Bool nl_local_2);
static void nl_fn_10(void);

static size_t nl_fn_11(const _Bool nl_local_1, const _Bool nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    size_t nl_match_value_1_3;
    _Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(nl_type_10));
    if (!nl_grant_3) {
        nl_match_value_1_3 = ((size_t)UINTMAX_C(201));
    } else {
        const nl_grant_bundle nl_local_3 = {nl_grant_3, nl_grant_3};
        (void)nl_local_3;
        const nl_grant_bundle nl_pattern_4 = nl_local_3;
        const uintptr_t nl_local_4 = nl_pattern_4.f0;
        (void)nl_local_4;
        const uintptr_t nl_local_5 = nl_pattern_4.f1;
        (void)nl_local_5;
        const uintptr_t nl_local_6 = nl_local_5;
        (void)nl_local_6;
        const uint8_t nl_local_7 = 0;
        (void)nl_local_7;
        uintptr_t nl_loan_result_14;
        {
            const uint8_t nl_member_20 = 61;
            const nl_type_10 nl_product_18 = { .f0 = nl_member_20, };
            *(nl_type_10 *)nl_local_6 = nl_product_18;
            nl_loan_result_14 = nl_local_6;
        }
        const uintptr_t nl_local_9 = nl_loan_result_14;
        (void)nl_local_9;
        const size_t nl_member_26 = ((size_t)UINTMAX_C(3));
        const uint8_t nl_member_28 = nl_local_7;
        const uintptr_t nl_member_30 = nl_local_9;
        const uintptr_t nl_member_32 = nl_local_4;
        const nl_type_12 nl_product_24 = { .f0 = nl_member_26, .f1 = nl_member_28, .f2 = nl_member_30, .f3 = nl_member_32, };
        const nl_type_12 nl_local_10 = nl_product_24;
        (void)nl_local_10;
        nl_type_12 nl_loop_value_38;
        size_t nl_loop_carry_38 = ((size_t)UINTMAX_C(0));
        nl_type_12 nl_loop_carry_38_1 = nl_local_10;
        size_t nl_loop_carry_38_2 = ((size_t)UINTMAX_C(0));
        for (;;) {
            const size_t nl_local_11 = nl_loop_carry_38;
            (void)nl_local_11;
            const nl_type_12 nl_local_12 = nl_loop_carry_38_1;
            (void)nl_local_12;
            const size_t nl_local_13 = nl_loop_carry_38_2;
            (void)nl_local_13;
            const nl_type_12 nl_pattern_3 = nl_local_12;
            const size_t nl_local_14 = nl_pattern_3.f0;
            (void)nl_local_14;
            const uint8_t nl_local_15 = nl_pattern_3.f1;
            (void)nl_local_15;
            const uintptr_t nl_local_16 = nl_pattern_3.f2;
            (void)nl_local_16;
            const uintptr_t nl_local_17 = nl_pattern_3.f3;
            (void)nl_local_17;
            const _Bool nl_binary_10 = nl_local_11 < ((size_t)UINTMAX_C(2));
            if (nl_binary_10) {
                uint8_t nl_loan_result_2;
                {
                    const nl_type_10 *const nl_grant_ref_6 = (const nl_type_10 *)nl_local_16;
                    const nl_type_10 *const nl_local_19 = nl_grant_ref_6;
                    (void)nl_local_19;
                    const uint8_t *const nl_field_ref_10 = &(nl_local_19->f0);
                    const uint8_t nl_read_11 = *nl_field_ref_10;
                    nl_loan_result_2 = nl_read_11;
                }
                const uint8_t nl_local_20 = nl_loan_result_2;
                (void)nl_local_20;
                const uint8_t nl_int_16_0 = nl_local_20;
                const uint8_t nl_int_16_1 = 61;
                const _Bool nl_binary_16 = (_Bool)((uintmax_t)nl_int_16_0 == (uintmax_t)nl_int_16_1);
                if (!(nl_binary_16)) {
                    fputs("NewLang: assertion failed\n", stderr);
                    abort();
                }
                if (nl_local_1) {
                    const size_t nl_int_4_0 = nl_local_11;
                    const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                    const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                    const size_t nl_loop_next_15_0 = nl_binary_4;
                    const size_t nl_member_7 = ((size_t)UINTMAX_C(21));
                    const uint8_t nl_member_9 = nl_local_15;
                    const uintptr_t nl_member_11 = nl_local_16;
                    const uintptr_t nl_member_13 = nl_local_17;
                    const nl_type_12 nl_product_5 = { .f0 = nl_member_7, .f1 = nl_member_9, .f2 = nl_member_11, .f3 = nl_member_13, };
                    const nl_type_12 nl_loop_next_15_1 = nl_product_5;
                    const size_t nl_loop_next_15_2 = ((size_t)UINTMAX_C(81));
                    nl_loop_carry_38 = nl_loop_next_15_0;
                    nl_loop_carry_38_1 = nl_loop_next_15_1;
                    nl_loop_carry_38_2 = nl_loop_next_15_2;
                    continue;
                } else {
                    const size_t nl_int_4_0 = nl_local_11;
                    const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                    const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                    const size_t nl_loop_next_15_0 = nl_binary_4;
                    const size_t nl_member_7 = ((size_t)UINTMAX_C(32));
                    const uint8_t nl_member_9 = nl_local_15;
                    const uintptr_t nl_member_11 = nl_local_16;
                    const uintptr_t nl_member_13 = nl_local_17;
                    const nl_type_12 nl_product_5 = { .f0 = nl_member_7, .f1 = nl_member_9, .f2 = nl_member_11, .f3 = nl_member_13, };
                    const nl_type_12 nl_loop_next_15_1 = nl_product_5;
                    const size_t nl_loop_next_15_2 = ((size_t)UINTMAX_C(92));
                    nl_loop_carry_38 = nl_loop_next_15_0;
                    nl_loop_carry_38_1 = nl_loop_next_15_1;
                    nl_loop_carry_38_2 = nl_loop_next_15_2;
                    continue;
                }
            } else {
                if (nl_local_1) {
                    const _Bool nl_binary_4 = nl_local_14 == ((size_t)UINTMAX_C(21));
                    _Bool nl_if_value_5_5;
                    if (nl_binary_4) {
                        const _Bool nl_binary_4 = nl_local_13 == ((size_t)UINTMAX_C(81));
                        nl_if_value_5_5 = nl_binary_4;
                    } else {
                        nl_if_value_5_5 = 0;
                    }
                    if (!(nl_if_value_5_5)) {
                        fputs("NewLang: assertion failed\n", stderr);
                        abort();
                    }
                } else {
                    const _Bool nl_binary_4 = nl_local_14 == ((size_t)UINTMAX_C(32));
                    _Bool nl_if_value_5_5;
                    if (nl_binary_4) {
                        const _Bool nl_binary_4 = nl_local_13 == ((size_t)UINTMAX_C(92));
                        nl_if_value_5_5 = nl_binary_4;
                    } else {
                        nl_if_value_5_5 = 0;
                    }
                    if (!(nl_if_value_5_5)) {
                        fputs("NewLang: assertion failed\n", stderr);
                        abort();
                    }
                }
                if (nl_local_2) {
                    uintptr_t nl_loan_result_2;
                    {
                        nl_loan_result_2 = nl_local_16;
                    }
                    const uintptr_t nl_local_19 = nl_loan_result_2;
                    (void)nl_local_19;
                    const uintptr_t nl_local_20 = nl_local_19;
                    (void)nl_local_20;
                    nl_release_one((void *)nl_local_17);
                    return ((size_t)UINTMAX_C(153));
                } else {
                    const size_t nl_member_4 = nl_local_13;
                    const uint8_t nl_member_6 = nl_local_15;
                    const uintptr_t nl_member_8 = nl_local_16;
                    const uintptr_t nl_member_10 = nl_local_17;
                    const nl_type_12 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, .f2 = nl_member_8, .f3 = nl_member_10, };
                    nl_loop_value_38 = nl_product_2;
                    break;
                }
            }
        }
        const nl_type_12 nl_local_11 = nl_loop_value_38;
        (void)nl_local_11;
        const nl_type_12 nl_pattern_42 = nl_local_11;
        const size_t nl_local_12 = nl_pattern_42.f0;
        (void)nl_local_12;
        const uint8_t nl_local_13 = nl_pattern_42.f1;
        (void)nl_local_13;
        const uintptr_t nl_local_14 = nl_pattern_42.f2;
        (void)nl_local_14;
        const uintptr_t nl_local_15 = nl_pattern_42.f3;
        (void)nl_local_15;
        uint8_t nl_loan_result_47;
        {
            const nl_type_10 *const nl_grant_ref_51 = (const nl_type_10 *)nl_local_14;
            const nl_type_10 *const nl_local_17 = nl_grant_ref_51;
            (void)nl_local_17;
            const uint8_t *const nl_field_ref_55 = &(nl_local_17->f0);
            const uint8_t nl_read_56 = *nl_field_ref_55;
            nl_loan_result_47 = nl_read_56;
        }
        const uint8_t nl_local_18 = nl_loan_result_47;
        (void)nl_local_18;
        const uint8_t nl_int_61_0 = nl_local_18;
        const uint8_t nl_int_61_1 = 61;
        const _Bool nl_binary_61 = (_Bool)((uintmax_t)nl_int_61_0 == (uintmax_t)nl_int_61_1);
        if (!(nl_binary_61)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        uintptr_t nl_loan_result_64;
        {
            nl_loan_result_64 = nl_local_14;
        }
        const uintptr_t nl_local_20 = nl_loan_result_64;
        (void)nl_local_20;
        const uintptr_t nl_local_21 = nl_local_20;
        (void)nl_local_21;
        nl_release_one((void *)nl_local_15);
        nl_match_value_1_3 = nl_local_12;
    }
    return nl_match_value_1_3;
}

static void nl_fn_10(void)
{
    const _Bool nl_actual_2_0 = ((_Bool)1);
    const _Bool nl_actual_2_1 = ((_Bool)1);
    const size_t nl_call_2 = nl_fn_11(nl_actual_2_0, nl_actual_2_1);
    const size_t nl_local_3 = nl_call_2;
    (void)nl_local_3;
    const _Bool nl_actual_7_0 = ((_Bool)0);
    const _Bool nl_actual_7_1 = ((_Bool)0);
    const size_t nl_call_7 = nl_fn_11(nl_actual_7_0, nl_actual_7_1);
    const size_t nl_local_6 = nl_call_7;
    (void)nl_local_6;
    const _Bool nl_actual_12_0 = ((_Bool)1);
    const _Bool nl_actual_12_1 = ((_Bool)0);
    const size_t nl_call_12 = nl_fn_11(nl_actual_12_0, nl_actual_12_1);
    const size_t nl_local_9 = nl_call_12;
    (void)nl_local_9;
    const _Bool nl_binary_19 = nl_local_3 == ((size_t)UINTMAX_C(153));
    _Bool nl_if_value_1_20;
    if (nl_binary_19) {
        nl_if_value_1_20 = 1;
    } else {
        const _Bool nl_binary_4 = nl_local_3 == ((size_t)UINTMAX_C(201));
        nl_if_value_1_20 = nl_binary_4;
    }
    if (!(nl_if_value_1_20)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_25 = nl_local_6 == ((size_t)UINTMAX_C(92));
    _Bool nl_if_value_1_26;
    if (nl_binary_25) {
        nl_if_value_1_26 = 1;
    } else {
        const _Bool nl_binary_4 = nl_local_6 == ((size_t)UINTMAX_C(201));
        nl_if_value_1_26 = nl_binary_4;
    }
    if (!(nl_if_value_1_26)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_31 = nl_local_9 == ((size_t)UINTMAX_C(81));
    _Bool nl_if_value_1_32;
    if (nl_binary_31) {
        nl_if_value_1_32 = 1;
    } else {
        const _Bool nl_binary_4 = nl_local_9 == ((size_t)UINTMAX_C(201));
        nl_if_value_1_32 = nl_binary_4;
    }
    if (!(nl_if_value_1_32)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
