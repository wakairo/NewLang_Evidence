#include <stdint.h>
#include <stdio.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
_Static_assert(sizeof(_Bool) == 1 && _Alignof(_Bool) == 1, "NewLang bool target layout");
typedef struct { size_t f0; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 8 && _Alignof(nl_type_10) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
typedef struct { nl_type_10 f0; uint8_t f1; _Bool f2; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 16 && _Alignof(nl_type_11) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f2) == 9, "NewLang nominal field layout");
typedef struct { nl_type_10 f0; nl_type_11 f1; size_t f2; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 32 && _Alignof(nl_type_12) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f2) == 24, "NewLang nominal field layout");
static nl_type_11 nl_fn_10(const uint8_t nl_local_10, const nl_type_10 nl_local_11, const _Bool nl_local_12);
static nl_type_12 nl_fn_12(const nl_type_11 nl_local_6, const nl_type_11 nl_local_7, const _Bool nl_local_8, const nl_type_10 nl_local_9);
static void nl_fn_11(void);

static nl_type_11 nl_fn_10(const uint8_t nl_local_10, const nl_type_10 nl_local_11, const _Bool nl_local_12)
{
    (void)nl_local_10;
    (void)nl_local_11;
    (void)nl_local_12;
    const _Bool nl_member_4 = nl_local_12;
    const uint8_t nl_member_6 = nl_local_10;
    const nl_type_10 nl_member_8 = nl_local_11;
    const nl_type_11 nl_product_2 = { .f2 = nl_member_4, .f1 = nl_member_6, .f0 = nl_member_8, };
    return nl_product_2;
}

static nl_type_12 nl_fn_12(const nl_type_11 nl_local_6, const nl_type_11 nl_local_7, const _Bool nl_local_8, const nl_type_10 nl_local_9)
{
    (void)nl_local_6;
    (void)nl_local_7;
    (void)nl_local_8;
    (void)nl_local_9;
    nl_type_11 nl_if_value_1_3;
    if (nl_local_8) {
        const nl_type_11 nl_local_10 = nl_local_6;
        (void)nl_local_10;
        nl_if_value_1_3 = nl_local_10;
    } else {
        const uint8_t nl_actual_2_0 = nl_local_7.f1;
        const nl_type_10 nl_actual_2_1 = nl_local_7.f0;
        const _Bool nl_actual_2_2 = nl_local_7.f2;
        const nl_type_11 nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2);
        nl_if_value_1_3 = nl_call_2;
    }
    nl_type_11 nl_local_10 = nl_if_value_1_3;
    (void)nl_local_10;
    nl_type_10 nl_loan_result_6;
    {
        nl_type_10 *const nl_local_11 = &nl_local_10.f0;
        const nl_type_10 nl_incoming_8 = nl_local_9;
        const nl_type_10 nl_replace_old_8 = *nl_local_11;
        *nl_local_11 = nl_incoming_8;
        nl_loan_result_6 = nl_replace_old_8;
    }
    const nl_type_10 nl_local_12 = nl_loan_result_6;
    (void)nl_local_12;
    const nl_type_10 nl_local_13 = nl_local_6.f0;
    (void)nl_local_13;
    const nl_type_10 nl_member_18 = nl_local_12;
    const nl_type_11 nl_member_20 = nl_local_10;
    const size_t nl_member_22 = nl_local_13.f0;
    const nl_type_12 nl_product_16 = { .f0 = nl_member_18, .f1 = nl_member_20, .f2 = nl_member_22, };
    return nl_product_16;
}

static void nl_fn_11(void)
{
    const _Bool nl_binary_4 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(5));
    const _Bool nl_local_1 = nl_binary_4;
    (void)nl_local_1;
    const _Bool nl_binary_9 = ((size_t)UINTMAX_C(5)) < ((size_t)UINTMAX_C(2));
    const _Bool nl_local_2 = nl_binary_9;
    (void)nl_local_2;
    const uint8_t nl_member_14 = 23;
    const _Bool nl_member_16 = nl_local_2;
    const size_t nl_member_19 = ((size_t)UINTMAX_C(101));
    const nl_type_10 nl_product_17 = { .f0 = nl_member_19, };
    const nl_type_10 nl_member_20 = nl_product_17;
    const nl_type_11 nl_product_12 = { .f1 = nl_member_14, .f2 = nl_member_16, .f0 = nl_member_20, };
    const nl_type_11 nl_local_3 = nl_product_12;
    (void)nl_local_3;
    const size_t nl_member_26 = ((size_t)UINTMAX_C(271));
    const nl_type_10 nl_product_24 = { .f0 = nl_member_26, };
    const nl_type_10 nl_member_27 = nl_product_24;
    const _Bool nl_member_29 = nl_local_1;
    const uint8_t nl_member_31 = 57;
    const nl_type_11 nl_product_23 = { .f0 = nl_member_27, .f2 = nl_member_29, .f1 = nl_member_31, };
    const nl_type_11 nl_local_4 = nl_product_23;
    (void)nl_local_4;
    const size_t nl_member_36 = ((size_t)UINTMAX_C(401));
    const nl_type_10 nl_product_34 = { .f0 = nl_member_36, };
    const nl_type_10 nl_local_5 = nl_product_34;
    (void)nl_local_5;
    const nl_type_11 nl_actual_39_0 = nl_local_3;
    const nl_type_11 nl_actual_39_1 = nl_local_4;
    const _Bool nl_actual_39_2 = nl_local_1;
    const nl_type_10 nl_actual_39_3 = nl_local_5;
    const nl_type_12 nl_call_39 = nl_fn_12(nl_actual_39_0, nl_actual_39_1, nl_actual_39_2, nl_actual_39_3);
    const nl_type_12 nl_local_14 = nl_call_39;
    (void)nl_local_14;
    const nl_type_12 nl_pattern_47 = nl_local_14;
    const nl_type_10 nl_local_15 = nl_pattern_47.f0;
    (void)nl_local_15;
    const nl_type_11 nl_local_16 = nl_pattern_47.f1;
    (void)nl_local_16;
    const size_t nl_local_17 = nl_pattern_47.f2;
    (void)nl_local_17;
    const size_t nl_local_18 = nl_local_15.f0;
    (void)nl_local_18;
    const uint8_t nl_local_19 = nl_local_16.f1;
    (void)nl_local_19;
    const _Bool nl_local_20 = nl_local_16.f2;
    (void)nl_local_20;
    const nl_type_10 nl_local_21 = nl_local_16.f0;
    (void)nl_local_21;
    const size_t nl_local_22 = nl_local_21.f0;
    (void)nl_local_22;
    const nl_type_11 nl_actual_66_0 = nl_local_3;
    const nl_type_11 nl_actual_66_1 = nl_local_4;
    const _Bool nl_actual_66_2 = nl_local_2;
    const nl_type_10 nl_actual_66_3 = nl_local_5;
    const nl_type_12 nl_call_66 = nl_fn_12(nl_actual_66_0, nl_actual_66_1, nl_actual_66_2, nl_actual_66_3);
    const nl_type_12 nl_local_31 = nl_call_66;
    (void)nl_local_31;
    const nl_type_10 nl_local_32 = nl_local_31.f0;
    (void)nl_local_32;
    const size_t nl_local_33 = nl_local_32.f0;
    (void)nl_local_33;
    const nl_type_11 nl_pattern_80 = nl_local_31.f1;
    const nl_type_10 nl_local_34 = nl_pattern_80.f0;
    (void)nl_local_34;
    const uint8_t nl_local_35 = nl_pattern_80.f1;
    (void)nl_local_35;
    const _Bool nl_local_36 = nl_pattern_80.f2;
    (void)nl_local_36;
    const size_t nl_local_37 = nl_local_34.f0;
    (void)nl_local_37;
    const nl_type_10 nl_local_38 = nl_local_4.f0;
    (void)nl_local_38;
    const size_t nl_local_39 = nl_local_38.f0;
    (void)nl_local_39;
    printf("%ju,%ju,%ju,%ju,%ju,%ju,%ju,%ju,%ju,%ju,%ju,%ju\n", (uintmax_t)nl_local_1, (uintmax_t)nl_local_2, (uintmax_t)nl_local_17, (uintmax_t)nl_local_18, (uintmax_t)nl_local_19, (uintmax_t)nl_local_20, (uintmax_t)nl_local_22, (uintmax_t)nl_local_33, (uintmax_t)nl_local_35, (uintmax_t)nl_local_36, (uintmax_t)nl_local_37, (uintmax_t)nl_local_39);
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
