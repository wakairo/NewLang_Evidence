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
typedef struct { uintptr_t f0; uintptr_t f1; uint8_t f2; size_t f3; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 32 && _Alignof(nl_type_12) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f2) == 16, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f3) == 24, "NewLang nominal field layout");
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
        const uintptr_t nl_local_4 = nl_local_3;
        (void)nl_local_4;
        const uint8_t nl_local_5 = 0;
        (void)nl_local_5;
        uintptr_t nl_loan_result_14;
        {
            const uint8_t nl_member_20 = 17;
            const nl_type_10 nl_product_18 = { .f0 = nl_member_20, };
            *(nl_type_10 *)nl_local_4 = nl_product_18;
            nl_loan_result_14 = nl_local_4;
        }
        const uintptr_t nl_local_7 = nl_loan_result_14;
        (void)nl_local_7;
        nl_type_12 nl_loop_value_34;
        size_t nl_loop_carry_34 = ((size_t)UINTMAX_C(0));
        const uintptr_t nl_member_27 = nl_local_7;
        const uintptr_t nl_member_29 = nl_local_2;
        const uint8_t nl_member_31 = nl_local_5;
        const size_t nl_member_33 = ((size_t)UINTMAX_C(0));
        const nl_type_12 nl_product_25 = { .f0 = nl_member_27, .f1 = nl_member_29, .f2 = nl_member_31, .f3 = nl_member_33, };
        nl_type_12 nl_loop_carry_34_1 = nl_product_25;
        for (;;) {
            const size_t nl_local_8 = nl_loop_carry_34;
            (void)nl_local_8;
            const nl_type_12 nl_local_9 = nl_loop_carry_34_1;
            (void)nl_local_9;
            const nl_type_12 nl_pattern_3 = nl_local_9;
            const uintptr_t nl_local_10 = nl_pattern_3.f0;
            (void)nl_local_10;
            const uintptr_t nl_local_11 = nl_pattern_3.f1;
            (void)nl_local_11;
            const uint8_t nl_local_12 = nl_pattern_3.f2;
            (void)nl_local_12;
            const size_t nl_local_13 = nl_pattern_3.f3;
            (void)nl_local_13;
            const _Bool nl_binary_10 = nl_local_8 < ((size_t)UINTMAX_C(3));
            if (nl_binary_10) {
                const size_t nl_int_4_0 = nl_local_8;
                const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                const size_t nl_loop_next_16_0 = nl_binary_4;
                const uintptr_t nl_member_7 = nl_local_10;
                const uintptr_t nl_member_9 = nl_local_11;
                const uint8_t nl_member_11 = nl_local_12;
                const size_t nl_int_14_0 = nl_local_8;
                const size_t nl_int_14_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_14 = (size_t)((uintmax_t)nl_int_14_0 + (uintmax_t)nl_int_14_1);
                const size_t nl_member_15 = nl_binary_14;
                const nl_type_12 nl_product_5 = { .f0 = nl_member_7, .f1 = nl_member_9, .f2 = nl_member_11, .f3 = nl_member_15, };
                const nl_type_12 nl_loop_next_16_1 = nl_product_5;
                nl_loop_carry_34 = nl_loop_next_16_0;
                nl_loop_carry_34_1 = nl_loop_next_16_1;
                continue;
            } else {
                const uintptr_t nl_member_4 = nl_local_10;
                const uintptr_t nl_member_6 = nl_local_11;
                const uint8_t nl_member_8 = nl_local_12;
                const size_t nl_member_10 = nl_local_13;
                const nl_type_12 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, .f2 = nl_member_8, .f3 = nl_member_10, };
                nl_loop_value_34 = nl_product_2;
                break;
            }
        }
        const nl_type_12 nl_local_8 = nl_loop_value_34;
        (void)nl_local_8;
        const nl_type_12 nl_pattern_38 = nl_local_8;
        const uintptr_t nl_local_9 = nl_pattern_38.f0;
        (void)nl_local_9;
        const uintptr_t nl_local_10 = nl_pattern_38.f1;
        (void)nl_local_10;
        const uint8_t nl_local_11 = nl_pattern_38.f2;
        (void)nl_local_11;
        const size_t nl_local_12 = nl_pattern_38.f3;
        (void)nl_local_12;
        uint8_t nl_loan_result_43;
        {
            const nl_type_10 *const nl_grant_ref_47 = (const nl_type_10 *)nl_local_9;
            const nl_type_10 *const nl_local_14 = nl_grant_ref_47;
            (void)nl_local_14;
            const uint8_t *const nl_field_ref_51 = &(nl_local_14->f0);
            const uint8_t nl_read_52 = *nl_field_ref_51;
            nl_loan_result_43 = nl_read_52;
        }
        const uint8_t nl_local_15 = nl_loan_result_43;
        (void)nl_local_15;
        const uint8_t nl_int_57_0 = nl_local_15;
        const uint8_t nl_int_57_1 = 17;
        const _Bool nl_binary_57 = (_Bool)((uintmax_t)nl_int_57_0 == (uintmax_t)nl_int_57_1);
        _Bool nl_if_value_2_58;
        if (nl_binary_57) {
            const _Bool nl_binary_4 = nl_local_12 == ((size_t)UINTMAX_C(3));
            nl_if_value_2_58 = nl_binary_4;
        } else {
            nl_if_value_2_58 = 0;
        }
        if (!(nl_if_value_2_58)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        uintptr_t nl_loan_result_61;
        {
            nl_loan_result_61 = nl_local_9;
        }
        const uintptr_t nl_local_17 = nl_loan_result_61;
        (void)nl_local_17;
        const uintptr_t nl_local_18 = nl_local_17;
        (void)nl_local_18;
        nl_release_one((void *)nl_local_10);
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
