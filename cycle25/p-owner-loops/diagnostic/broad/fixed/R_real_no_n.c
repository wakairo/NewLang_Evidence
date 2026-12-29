#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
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
typedef struct { uintptr_t f0; uintptr_t f1; uint8_t f2; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 24 && _Alignof(nl_type_12) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f2) == 16, "NewLang nominal field layout");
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
        nl_type_12 nl_loop_value_32;
        size_t nl_loop_carry_32 = ((size_t)UINTMAX_C(0));
        const uintptr_t nl_member_27 = nl_local_7;
        const uintptr_t nl_member_29 = nl_local_2;
        const uint8_t nl_member_31 = nl_local_5;
        const nl_type_12 nl_product_25 = { .f0 = nl_member_27, .f1 = nl_member_29, .f2 = nl_member_31, };
        nl_type_12 nl_loop_carry_32_1 = nl_product_25;
        for (;;) {
            const size_t nl_local_8 = nl_loop_carry_32;
            (void)nl_local_8;
            const nl_type_12 nl_local_9 = nl_loop_carry_32_1;
            (void)nl_local_9;
            const nl_type_12 nl_pattern_3 = nl_local_9;
            const uintptr_t nl_local_10 = nl_pattern_3.f0;
            (void)nl_local_10;
            const uintptr_t nl_local_11 = nl_pattern_3.f1;
            (void)nl_local_11;
            const uint8_t nl_local_12 = nl_pattern_3.f2;
            (void)nl_local_12;
            const _Bool nl_binary_9 = nl_local_8 < ((size_t)UINTMAX_C(3));
            if (nl_binary_9) {
                const size_t nl_int_4_0 = nl_local_8;
                const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                const size_t nl_loop_next_12_0 = nl_binary_4;
                const uintptr_t nl_member_7 = nl_local_10;
                const uintptr_t nl_member_9 = nl_local_11;
                const uint8_t nl_member_11 = nl_local_12;
                const nl_type_12 nl_product_5 = { .f0 = nl_member_7, .f1 = nl_member_9, .f2 = nl_member_11, };
                const nl_type_12 nl_loop_next_12_1 = nl_product_5;
                nl_loop_carry_32 = nl_loop_next_12_0;
                nl_loop_carry_32_1 = nl_loop_next_12_1;
                continue;
            } else {
                const uintptr_t nl_member_4 = nl_local_10;
                const uintptr_t nl_member_6 = nl_local_11;
                const uint8_t nl_member_8 = nl_local_12;
                const nl_type_12 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, .f2 = nl_member_8, };
                nl_loop_value_32 = nl_product_2;
                break;
            }
        }
        const nl_type_12 nl_local_8 = nl_loop_value_32;
        (void)nl_local_8;
        const nl_type_12 nl_pattern_36 = nl_local_8;
        const uintptr_t nl_local_9 = nl_pattern_36.f0;
        (void)nl_local_9;
        const uintptr_t nl_local_10 = nl_pattern_36.f1;
        (void)nl_local_10;
        const uint8_t nl_local_11 = nl_pattern_36.f2;
        (void)nl_local_11;
        uintptr_t nl_loan_result_40;
        {
            nl_loan_result_40 = nl_local_9;
        }
        const uintptr_t nl_local_13 = nl_loan_result_40;
        (void)nl_local_13;
        const uintptr_t nl_local_14 = nl_local_13;
        (void)nl_local_14;
        nl_release_one((void *)nl_local_10);
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
