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
typedef struct { uint8_t tag; union { uintptr_t some; }; } nl_type_13;
_Static_assert(sizeof(nl_type_13) == 16 && _Alignof(nl_type_13) == 8 && offsetof(nl_type_13, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_13, some) == 8 && sizeof(uintptr_t) == 8 && _Alignof(uintptr_t) == 8, "NewLang payload target layout");
typedef struct { nl_type_13 f0; uint8_t f1; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 24 && _Alignof(nl_type_11) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 16, "NewLang nominal field layout");
typedef struct { uintptr_t f0; uintptr_t f1; } nl_type_14;
_Static_assert(sizeof(nl_type_14) == 16 && _Alignof(nl_type_14) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_14, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_14, f1) == 8, "NewLang nominal field layout");
typedef struct { uintptr_t f0; uintptr_t f1; uint8_t f2; } nl_type_15;
_Static_assert(sizeof(nl_type_15) == 24 && _Alignof(nl_type_15) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_15, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_15, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_15, f2) == 16, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { uint8_t some; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, some) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
static void nl_fn_11(const size_t nl_local_1);
static void nl_fn_10(void);

static void nl_fn_11(const size_t nl_local_1)
{
    (void)nl_local_1;
    _Static_assert(sizeof(nl_type_11) == 24 && _Alignof(nl_type_11) == 8 && _Alignof(max_align_t) >= 8, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(nl_type_11));
    if (!nl_grant_3) {
    } else {
        const nl_grant_bundle nl_local_2 = {nl_grant_3, nl_grant_3};
        (void)nl_local_2;
        const nl_grant_bundle nl_pattern_4 = nl_local_2;
        const uintptr_t nl_local_3 = nl_pattern_4.f0;
        (void)nl_local_3;
        const uintptr_t nl_local_4 = nl_pattern_4.f1;
        (void)nl_local_4;
        const uintptr_t nl_local_5 = nl_local_4;
        (void)nl_local_5;
        const uint8_t nl_local_6 = 0;
        (void)nl_local_6;
        uintptr_t nl_loan_result_14;
        {
            nl_type_13 nl_result_19 = {.tag = 1};
            const nl_type_13 nl_member_20 = nl_result_19;
            const uint8_t nl_member_22 = 7;
            const nl_type_11 nl_product_18 = { .f0 = nl_member_20, .f1 = nl_member_22, };
            *(nl_type_11 *)nl_local_5 = nl_product_18;
            nl_loan_result_14 = nl_local_5;
        }
        const uintptr_t nl_local_8 = nl_loan_result_14;
        (void)nl_local_8;
        const uintptr_t nl_member_28 = nl_local_8;
        const uintptr_t nl_member_30 = nl_local_3;
        const uint8_t nl_member_32 = nl_local_6;
        const nl_type_15 nl_product_26 = { .f0 = nl_member_28, .f1 = nl_member_30, .f2 = nl_member_32, };
        const nl_type_15 nl_local_9 = nl_product_26;
        (void)nl_local_9;
        const uint8_t nl_local_10 = 1;
        (void)nl_local_10;
        const _Bool nl_binary_40 = nl_local_1 < ((size_t)UINTMAX_C(1));
        nl_type_10 nl_if_value_2_41;
        if (nl_binary_40) {
            nl_type_10 nl_result_2 = {.tag = 1};
            nl_if_value_2_41 = nl_result_2;
        } else {
            nl_type_10 nl_result_3 = {.tag = 2, .some = 1};
            nl_if_value_2_41 = nl_result_3;
        }
        const nl_type_10 nl_local_11 = nl_if_value_2_41;
        (void)nl_local_11;
        const size_t nl_local_12 = ((size_t)UINTMAX_C(1));
        (void)nl_local_12;
        const _Bool nl_binary_49 = nl_local_12 < ((size_t)UINTMAX_C(2));
        nl_type_15 nl_if_value_2_50;
        if (nl_binary_49) {
            nl_if_value_2_50 = nl_local_9;
        } else {
            nl_if_value_2_50 = nl_local_9;
        }
        const nl_type_15 nl_local_13 = nl_if_value_2_50;
        (void)nl_local_13;
        const nl_type_15 nl_pattern_55 = nl_local_13;
        const uintptr_t nl_local_14 = nl_pattern_55.f0;
        (void)nl_local_14;
        const uintptr_t nl_local_15 = nl_pattern_55.f1;
        (void)nl_local_15;
        const uint8_t nl_local_16 = nl_pattern_55.f2;
        (void)nl_local_16;
        uintptr_t nl_loan_result_59;
        {
            nl_loan_result_59 = nl_local_14;
        }
        const uintptr_t nl_local_18 = nl_loan_result_59;
        (void)nl_local_18;
        const uintptr_t nl_local_19 = nl_local_18;
        (void)nl_local_19;
        nl_release_one((void *)nl_local_15);
    }
    return;
}

static void nl_fn_10(void)
{
    const size_t nl_actual_2_0 = ((size_t)UINTMAX_C(0));
    nl_fn_11(nl_actual_2_0);
    const size_t nl_actual_5_0 = ((size_t)UINTMAX_C(2));
    nl_fn_11(nl_actual_5_0);
    const size_t nl_actual_8_0 = ((size_t)UINTMAX_C(3));
    nl_fn_11(nl_actual_8_0);
    const size_t nl_actual_11_0 = ((size_t)UINTMAX_C(7));
    nl_fn_11(nl_actual_11_0);
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
