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
typedef struct { uint64_t f0; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 8 && _Alignof(nl_type_11) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
typedef struct { uint8_t f0; uint8_t f1; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 2 && _Alignof(nl_type_12) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 1, "NewLang nominal field layout");
static size_t nl_fn_11(const uint8_t nl_local_1);
static void nl_fn_10(void);

static size_t nl_fn_11(const uint8_t nl_local_1)
{
    (void)nl_local_1;
    size_t nl_match_value_1_3;
    _Static_assert(sizeof(nl_type_11) == 8 && _Alignof(nl_type_11) == 8 && _Alignof(max_align_t) >= 8, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(nl_type_11));
    if (!nl_grant_3) {
        nl_match_value_1_3 = ((size_t)UINTMAX_C(200));
    } else {
        const nl_grant_bundle nl_local_2 = {nl_grant_3, nl_grant_3};
        (void)nl_local_2;
        const nl_grant_bundle nl_pattern_4 = nl_local_2;
        const uintptr_t nl_local_3 = nl_pattern_4.f0;
        (void)nl_local_3;
        const uintptr_t nl_local_4 = nl_pattern_4.f1;
        (void)nl_local_4;
        {
            const uintptr_t *const nl_local_5 = &nl_local_4;
            (void)nl_local_5;
            const uintptr_t *const nl_actual_13_0 = nl_local_5;
            const size_t nl_actual_13_1 = ((size_t)UINTMAX_C(0));
            const uint8_t nl_actual_13_2 = (uint8_t)17;
            ((unsigned char *)*nl_actual_13_0)[nl_actual_13_1] = nl_actual_13_2;
        }
        const uint8_t nl_member_19 = 0;
        const uint8_t nl_member_21 = 0;
        const nl_type_12 nl_product_17 = { .f0 = nl_member_19, .f1 = nl_member_21, };
        const nl_type_12 nl_local_6 = nl_product_17;
        (void)nl_local_6;
        nl_type_12 nl_loop_value_27;
        size_t nl_loop_carry_27 = ((size_t)UINTMAX_C(0));
        size_t nl_loop_carry_27_1 = ((size_t)UINTMAX_C(4));
        nl_type_12 nl_loop_carry_27_2 = nl_local_6;
        for (;;) {
            const size_t nl_local_7 = nl_loop_carry_27;
            (void)nl_local_7;
            const size_t nl_local_8 = nl_loop_carry_27_1;
            (void)nl_local_8;
            const nl_type_12 nl_local_9 = nl_loop_carry_27_2;
            (void)nl_local_9;
            const nl_type_12 nl_pattern_3 = nl_local_9;
            const uint8_t nl_local_10 = nl_pattern_3.f0;
            (void)nl_local_10;
            const uint8_t nl_local_11 = nl_pattern_3.f1;
            (void)nl_local_11;
            const _Bool nl_binary_8 = nl_local_7 < ((size_t)UINTMAX_C(2));
            if (nl_binary_8) {
                const uint8_t nl_int_4_0 = nl_local_1;
                const uint8_t nl_int_4_1 = 1;
                const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
                if (nl_binary_4) {
                    const size_t nl_int_4_0 = nl_local_7;
                    const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                    const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                    const size_t nl_loop_next_11_0 = nl_binary_4;
                    const size_t nl_loop_next_11_1 = ((size_t)UINTMAX_C(27));
                    const uint8_t nl_member_8 = 65;
                    const uint8_t nl_member_10 = nl_local_11;
                    const nl_type_12 nl_product_6 = { .f0 = nl_member_8, .f1 = nl_member_10, };
                    const nl_type_12 nl_loop_next_11_2 = nl_product_6;
                    nl_loop_carry_27 = nl_loop_next_11_0;
                    nl_loop_carry_27_1 = nl_loop_next_11_1;
                    nl_loop_carry_27_2 = nl_loop_next_11_2;
                    continue;
                } else {
                    const size_t nl_int_4_0 = nl_local_7;
                    const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                    const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                    const size_t nl_loop_next_11_0 = nl_binary_4;
                    const size_t nl_loop_next_11_1 = ((size_t)UINTMAX_C(38));
                    const uint8_t nl_member_8 = 76;
                    const uint8_t nl_member_10 = nl_local_11;
                    const nl_type_12 nl_product_6 = { .f0 = nl_member_8, .f1 = nl_member_10, };
                    const nl_type_12 nl_loop_next_11_2 = nl_product_6;
                    nl_loop_carry_27 = nl_loop_next_11_0;
                    nl_loop_carry_27_1 = nl_loop_next_11_1;
                    nl_loop_carry_27_2 = nl_loop_next_11_2;
                    continue;
                }
            } else {
                const uint8_t nl_int_4_0 = nl_local_1;
                const uint8_t nl_int_4_1 = 2;
                const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
                if (nl_binary_4) {
                    const uint8_t nl_int_4_0 = nl_local_10;
                    const uint8_t nl_int_4_1 = 76;
                    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
                    _Bool nl_if_value_5_5;
                    if (nl_binary_4) {
                        const _Bool nl_binary_4 = nl_local_8 == ((size_t)UINTMAX_C(38));
                        nl_if_value_5_5 = nl_binary_4;
                    } else {
                        nl_if_value_5_5 = 0;
                    }
                    if (!(nl_if_value_5_5)) {
                        fputs("NewLang: assertion failed\n", stderr);
                        abort();
                    }
                    nl_release_one((void *)nl_local_3);
                    return ((size_t)UINTMAX_C(88));
                } else {
                    const uint8_t nl_int_4_0 = nl_local_1;
                    const uint8_t nl_int_4_1 = 1;
                    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
                    if (nl_binary_4) {
                        const uint8_t nl_int_4_0 = nl_local_10;
                        const uint8_t nl_int_4_1 = 65;
                        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
                        _Bool nl_if_value_6_5;
                        if (nl_binary_4) {
                            const _Bool nl_binary_4 = nl_local_8 == ((size_t)UINTMAX_C(27));
                            nl_if_value_6_5 = nl_binary_4;
                        } else {
                            nl_if_value_6_5 = 0;
                        }
                        if (!(nl_if_value_6_5)) {
                            fputs("NewLang: assertion failed\n", stderr);
                            abort();
                        }
                        {
                            const uintptr_t *const nl_local_12 = &nl_local_4;
                            (void)nl_local_12;
                            const uintptr_t *const nl_actual_14_0 = nl_local_12;
                            const size_t nl_actual_14_1 = ((size_t)UINTMAX_C(1));
                            const uint8_t nl_actual_14_2 = (uint8_t)99;
                            ((unsigned char *)*nl_actual_14_0)[nl_actual_14_1] = nl_actual_14_2;
                            const uintptr_t *const nl_actual_20_0 = nl_local_12;
                            const size_t nl_actual_20_1 = ((size_t)UINTMAX_C(2));
                            const uint8_t nl_actual_20_2 = (uint8_t)52;
                            ((unsigned char *)*nl_actual_20_0)[nl_actual_20_1] = nl_actual_20_2;
                        }
                        const uint8_t nl_member_26 = nl_local_10;
                        const uint8_t nl_member_28 = nl_local_11;
                        const nl_type_12 nl_product_24 = { .f0 = nl_member_26, .f1 = nl_member_28, };
                        nl_loop_value_27 = nl_product_24;
                        break;
                    } else {
                        const uint8_t nl_int_4_0 = nl_local_10;
                        const uint8_t nl_int_4_1 = 76;
                        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
                        _Bool nl_if_value_6_5;
                        if (nl_binary_4) {
                            const _Bool nl_binary_4 = nl_local_8 == ((size_t)UINTMAX_C(38));
                            nl_if_value_6_5 = nl_binary_4;
                        } else {
                            nl_if_value_6_5 = 0;
                        }
                        if (!(nl_if_value_6_5)) {
                            fputs("NewLang: assertion failed\n", stderr);
                            abort();
                        }
                        {
                            const uintptr_t *const nl_local_12 = &nl_local_4;
                            (void)nl_local_12;
                            const uintptr_t *const nl_actual_14_0 = nl_local_12;
                            const size_t nl_actual_14_1 = ((size_t)UINTMAX_C(1));
                            const uint8_t nl_actual_14_2 = (uint8_t)99;
                            ((unsigned char *)*nl_actual_14_0)[nl_actual_14_1] = nl_actual_14_2;
                            const uintptr_t *const nl_actual_20_0 = nl_local_12;
                            const size_t nl_actual_20_1 = ((size_t)UINTMAX_C(2));
                            const uint8_t nl_actual_20_2 = (uint8_t)143;
                            ((unsigned char *)*nl_actual_20_0)[nl_actual_20_1] = nl_actual_20_2;
                        }
                        const uint8_t nl_member_26 = nl_local_10;
                        const uint8_t nl_member_28 = nl_local_11;
                        const nl_type_12 nl_product_24 = { .f0 = nl_member_26, .f1 = nl_member_28, };
                        nl_loop_value_27 = nl_product_24;
                        break;
                    }
                }
            }
        }
        const nl_type_12 nl_local_7 = nl_loop_value_27;
        (void)nl_local_7;
        uint8_t nl_loan_result_30;
        {
            const uintptr_t *const nl_local_8 = &nl_local_4;
            (void)nl_local_8;
            const uintptr_t *const nl_actual_34_0 = nl_local_8;
            const size_t nl_actual_34_1 = ((size_t)UINTMAX_C(0));
            const uint8_t nl_raw_byte_34 = ((const unsigned char *)*nl_actual_34_0)[nl_actual_34_1];
            (void)nl_raw_byte_34;
            nl_loan_result_30 = (uint8_t)nl_raw_byte_34;
        }
        const uint8_t nl_local_9 = nl_loan_result_30;
        (void)nl_local_9;
        uint8_t nl_loan_result_38;
        {
            const uintptr_t *const nl_local_10 = &nl_local_4;
            (void)nl_local_10;
            const uintptr_t *const nl_actual_42_0 = nl_local_10;
            const size_t nl_actual_42_1 = ((size_t)UINTMAX_C(1));
            const uint8_t nl_raw_byte_42 = ((const unsigned char *)*nl_actual_42_0)[nl_actual_42_1];
            (void)nl_raw_byte_42;
            nl_loan_result_38 = (uint8_t)nl_raw_byte_42;
        }
        const uint8_t nl_local_11 = nl_loan_result_38;
        (void)nl_local_11;
        uint8_t nl_loan_result_46;
        {
            const uintptr_t *const nl_local_12 = &nl_local_4;
            (void)nl_local_12;
            const uintptr_t *const nl_actual_50_0 = nl_local_12;
            const size_t nl_actual_50_1 = ((size_t)UINTMAX_C(2));
            const uint8_t nl_raw_byte_50 = ((const unsigned char *)*nl_actual_50_0)[nl_actual_50_1];
            (void)nl_raw_byte_50;
            nl_loan_result_46 = (uint8_t)nl_raw_byte_50;
        }
        const uint8_t nl_local_13 = nl_loan_result_46;
        (void)nl_local_13;
        const uint8_t nl_int_56_0 = nl_local_9;
        const uint8_t nl_int_56_1 = 17;
        const _Bool nl_binary_56 = (_Bool)((uintmax_t)nl_int_56_0 == (uintmax_t)nl_int_56_1);
        _Bool nl_if_value_2_57;
        if (nl_binary_56) {
            const uint8_t nl_int_4_0 = nl_local_11;
            const uint8_t nl_int_4_1 = 99;
            const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
            nl_if_value_2_57 = nl_binary_4;
        } else {
            nl_if_value_2_57 = 0;
        }
        if (!(nl_if_value_2_57)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        const nl_type_12 nl_pattern_61 = nl_local_7;
        const uint8_t nl_local_14 = nl_pattern_61.f0;
        (void)nl_local_14;
        const uint8_t nl_local_15 = nl_pattern_61.f1;
        (void)nl_local_15;
        const uint8_t nl_int_66_0 = nl_local_1;
        const uint8_t nl_int_66_1 = 1;
        const _Bool nl_binary_66 = (_Bool)((uintmax_t)nl_int_66_0 == (uintmax_t)nl_int_66_1);
        if (nl_binary_66) {
            const uint8_t nl_int_4_0 = nl_local_13;
            const uint8_t nl_int_4_1 = 52;
            const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
            _Bool nl_if_value_3_5;
            if (nl_binary_4) {
                const uint8_t nl_int_4_0 = nl_local_14;
                const uint8_t nl_int_4_1 = 65;
                const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
                nl_if_value_3_5 = nl_binary_4;
            } else {
                nl_if_value_3_5 = 0;
            }
            if (!(nl_if_value_3_5)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
        } else {
            const uint8_t nl_int_4_0 = nl_local_13;
            const uint8_t nl_int_4_1 = 143;
            const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
            _Bool nl_if_value_3_5;
            if (nl_binary_4) {
                const uint8_t nl_int_4_0 = nl_local_14;
                const uint8_t nl_int_4_1 = 76;
                const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
                nl_if_value_3_5 = nl_binary_4;
            } else {
                nl_if_value_3_5 = 0;
            }
            if (!(nl_if_value_3_5)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
        }
        nl_release_one((void *)nl_local_3);
        nl_match_value_1_3 = ((size_t)UINTMAX_C(35));
    }
    return nl_match_value_1_3;
}

static void nl_fn_10(void)
{
    const uint8_t nl_actual_2_0 = 0;
    const size_t nl_call_2 = nl_fn_11(nl_actual_2_0);
    const size_t nl_local_2 = nl_call_2;
    (void)nl_local_2;
    const uint8_t nl_actual_6_0 = 1;
    const size_t nl_call_6 = nl_fn_11(nl_actual_6_0);
    const size_t nl_local_4 = nl_call_6;
    (void)nl_local_4;
    const uint8_t nl_actual_10_0 = 2;
    const size_t nl_call_10 = nl_fn_11(nl_actual_10_0);
    const size_t nl_local_6 = nl_call_10;
    (void)nl_local_6;
    const _Bool nl_binary_16 = nl_local_2 == ((size_t)UINTMAX_C(35));
    _Bool nl_if_value_1_17;
    if (nl_binary_16) {
        nl_if_value_1_17 = 1;
    } else {
        const _Bool nl_binary_4 = nl_local_2 == ((size_t)UINTMAX_C(200));
        nl_if_value_1_17 = nl_binary_4;
    }
    if (!(nl_if_value_1_17)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_22 = nl_local_4 == ((size_t)UINTMAX_C(35));
    _Bool nl_if_value_1_23;
    if (nl_binary_22) {
        nl_if_value_1_23 = 1;
    } else {
        const _Bool nl_binary_4 = nl_local_4 == ((size_t)UINTMAX_C(200));
        nl_if_value_1_23 = nl_binary_4;
    }
    if (!(nl_if_value_1_23)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_28 = nl_local_6 == ((size_t)UINTMAX_C(88));
    _Bool nl_if_value_1_29;
    if (nl_binary_28) {
        nl_if_value_1_29 = 1;
    } else {
        const _Bool nl_binary_4 = nl_local_6 == ((size_t)UINTMAX_C(200));
        nl_if_value_1_29 = nl_binary_4;
    }
    if (!(nl_if_value_1_29)) {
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
