#include <stdlib.h>
static unsigned seen_changes, seen_exits;
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { uint8_t f0; size_t f1; uint8_t f2; size_t f3; uint8_t f4; size_t f5; uint8_t f6; size_t f7; uint8_t f8; size_t f9; uint8_t f10; size_t f11; uint8_t f12; size_t f13; uint8_t f14; size_t f15; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 128 && _Alignof(nl_type_10) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f2) == 16, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f3) == 24, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f4) == 32, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f5) == 40, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f6) == 48, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f7) == 56, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f8) == 64, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f9) == 72, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f10) == 80, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f11) == 88, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f12) == 96, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f13) == 104, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f14) == 112, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f15) == 120, "NewLang nominal field layout");
typedef struct { uint8_t f0; nl_type_10 f1; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 136 && _Alignof(nl_type_11) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 8, "NewLang nominal field layout");
static nl_type_11 nl_fn_10(const _Bool nl_local_1);
static void nl_fn_11(void);

static nl_type_11 nl_fn_10(const _Bool nl_local_1)
{
    (void)nl_local_1;
    const size_t nl_member_4 = ((size_t)UINTMAX_C(65));
    const uint8_t nl_member_6 = 64;
    const size_t nl_member_8 = ((size_t)UINTMAX_C(63));
    const uint8_t nl_member_10 = 62;
    const size_t nl_member_12 = ((size_t)UINTMAX_C(61));
    const uint8_t nl_member_14 = 60;
    const size_t nl_member_16 = ((size_t)UINTMAX_C(59));
    const uint8_t nl_member_18 = 58;
    const size_t nl_member_20 = ((size_t)UINTMAX_C(57));
    const uint8_t nl_member_22 = 56;
    const size_t nl_member_24 = ((size_t)UINTMAX_C(55));
    const uint8_t nl_member_26 = 54;
    const size_t nl_member_28 = ((size_t)UINTMAX_C(53));
    const uint8_t nl_member_30 = 52;
    const size_t nl_member_32 = ((size_t)UINTMAX_C(51));
    const uint8_t nl_member_34 = 41;
    const nl_type_10 nl_product_2 = { .f15 = nl_member_4, .f14 = nl_member_6, .f13 = nl_member_8, .f12 = nl_member_10, .f11 = nl_member_12, .f10 = nl_member_14, .f9 = nl_member_16, .f8 = nl_member_18, .f7 = nl_member_20, .f6 = nl_member_22, .f5 = nl_member_24, .f4 = nl_member_26, .f3 = nl_member_28, .f2 = nl_member_30, .f1 = nl_member_32, .f0 = nl_member_34, };
    nl_type_10 nl_local_2 = nl_product_2;
    (void)nl_local_2;
    uint8_t nl_if_value_1_38;
    if (nl_local_1) {
        uint8_t nl_loan_result_2;
        {
            uint8_t *const nl_local_3 = &nl_local_2.f0;
            const uint8_t nl_incoming_4 = 143;
            const uint8_t nl_replace_old_4 = *nl_local_3;
            ++seen_changes;
            *nl_local_3 = nl_incoming_4;
            nl_loan_result_2 = nl_replace_old_4;
        }
        nl_if_value_1_38 = nl_loan_result_2;
    } else {
        nl_if_value_1_38 = nl_local_2.f0;
    }
    const uint8_t nl_local_3 = nl_if_value_1_38;
    (void)nl_local_3;
    const uint8_t nl_member_43 = nl_local_3;
    const nl_type_10 nl_member_45 = nl_local_2;
    const nl_type_11 nl_product_41 = { .f0 = nl_member_43, .f1 = nl_member_45, };
    return nl_product_41;
}

static void nl_fn_11(void)
{
    const _Bool nl_binary_5 = ((size_t)UINTMAX_C(1)) < ((size_t)UINTMAX_C(2));
    const _Bool nl_actual_2_0 = nl_binary_5;
    const nl_type_11 nl_call_2 = nl_fn_10(nl_actual_2_0);
    const nl_type_11 nl_local_4 = nl_call_2;
    (void)nl_local_4;
    const _Bool nl_binary_11 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(1));
    const _Bool nl_actual_8_0 = nl_binary_11;
    const nl_type_11 nl_call_8 = nl_fn_10(nl_actual_8_0);
    const nl_type_11 nl_local_8 = nl_call_8;
    (void)nl_local_8;
    (void)nl_local_4;
    (void)nl_local_8;
    if (nl_local_4.f0 != 41) abort();
    if (nl_local_4.f1.f0 != 143) abort();
    if (nl_local_8.f0 != 41) abort();
    if (nl_local_8.f1.f0 != 41) abort();
    if (nl_local_4.f1.f1 != 51) abort();
    if (nl_local_8.f1.f1 != 51) abort();
    if (nl_local_4.f1.f2 != 52) abort();
    if (nl_local_8.f1.f2 != 52) abort();
    if (nl_local_4.f1.f3 != 53) abort();
    if (nl_local_8.f1.f3 != 53) abort();
    if (nl_local_4.f1.f4 != 54) abort();
    if (nl_local_8.f1.f4 != 54) abort();
    if (nl_local_4.f1.f5 != 55) abort();
    if (nl_local_8.f1.f5 != 55) abort();
    if (nl_local_4.f1.f6 != 56) abort();
    if (nl_local_8.f1.f6 != 56) abort();
    if (nl_local_4.f1.f7 != 57) abort();
    if (nl_local_8.f1.f7 != 57) abort();
    if (nl_local_4.f1.f8 != 58) abort();
    if (nl_local_8.f1.f8 != 58) abort();
    if (nl_local_4.f1.f9 != 59) abort();
    if (nl_local_8.f1.f9 != 59) abort();
    if (nl_local_4.f1.f10 != 60) abort();
    if (nl_local_8.f1.f10 != 60) abort();
    if (nl_local_4.f1.f11 != 61) abort();
    if (nl_local_8.f1.f11 != 61) abort();
    if (nl_local_4.f1.f12 != 62) abort();
    if (nl_local_8.f1.f12 != 62) abort();
    if (nl_local_4.f1.f13 != 63) abort();
    if (nl_local_8.f1.f13 != 63) abort();
    if (nl_local_4.f1.f14 != 64) abort();
    if (nl_local_8.f1.f14 != 64) abort();
    if (nl_local_4.f1.f15 != 65) abort();
    if (nl_local_8.f1.f15 != 65) abort();
    return;
}

int main(void)
{
    nl_fn_11();
    if (seen_changes != 1 || seen_exits != 0) abort();
    return 0;
}
