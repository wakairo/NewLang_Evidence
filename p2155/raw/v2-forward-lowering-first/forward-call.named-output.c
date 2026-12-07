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
typedef struct { _Bool f0; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 1 && _Alignof(nl_type_11) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
typedef struct { size_t f0; nl_type_11 f1; uint8_t f2; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 16 && _Alignof(nl_type_12) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f2) == 9, "NewLang nominal field layout");
static nl_type_12 nl_fn_11(const nl_type_12 nl_local_3);
static nl_type_12 nl_fn_10(nl_type_12 nl_local_4, const nl_type_10 nl_local_5, const size_t nl_local_6, const _Bool nl_local_7);
static void nl_fn_12(void);

static nl_type_12 nl_fn_11(const nl_type_12 nl_local_3)
{
    (void)nl_local_3;
    return nl_local_3;
}

static nl_type_12 nl_fn_10(nl_type_12 nl_local_4, const nl_type_10 nl_local_5, const size_t nl_local_6, const _Bool nl_local_7)
{
    (void)nl_local_4;
    (void)nl_local_5;
    (void)nl_local_6;
    (void)nl_local_7;
    size_t nl_loan_result_2;
    {
        size_t *const nl_local_8 = &nl_local_4.f0;
        const size_t nl_incoming_4 = nl_local_6;
        const size_t nl_replace_old_4 = *nl_local_8;
        *nl_local_8 = nl_incoming_4;
        nl_loan_result_2 = nl_replace_old_4;
    }
    const size_t nl_local_9 = nl_loan_result_2;
    (void)nl_local_9;
    const nl_type_11 nl_pattern_10 = nl_local_4.f1;
    const _Bool nl_local_10 = nl_pattern_10.f0;
    (void)nl_local_10;
    const size_t nl_local_11 = nl_local_5.f0;
    (void)nl_local_11;
    size_t nl_if_value_1_16;
    if (nl_local_10) {
        nl_if_value_1_16 = nl_local_9;
    } else {
        nl_if_value_1_16 = nl_local_11;
    }
    const size_t nl_local_12 = nl_if_value_1_16;
    (void)nl_local_12;
    const _Bool nl_member_22 = nl_local_7;
    const nl_type_11 nl_product_20 = { .f0 = nl_member_22, };
    const nl_type_11 nl_member_23 = nl_product_20;
    const size_t nl_member_25 = nl_local_12;
    const uint8_t nl_member_27 = nl_local_4.f2;
    const nl_type_12 nl_product_19 = { .f1 = nl_member_23, .f0 = nl_member_25, .f2 = nl_member_27, };
    return nl_product_19;
}

static void nl_fn_12(void)
{
    const _Bool nl_binary_4 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(3));
    const _Bool nl_local_1 = nl_binary_4;
    (void)nl_local_1;
    const uint8_t nl_member_9 = 77;
    const size_t nl_member_11 = ((size_t)UINTMAX_C(4098));
    const _Bool nl_member_14 = nl_local_1;
    const nl_type_11 nl_product_12 = { .f0 = nl_member_14, };
    const nl_type_11 nl_member_15 = nl_product_12;
    const nl_type_12 nl_product_7 = { .f2 = nl_member_9, .f0 = nl_member_11, .f1 = nl_member_15, };
    const nl_type_12 nl_local_2 = nl_product_7;
    (void)nl_local_2;
    const nl_type_12 nl_actual_19_0 = nl_local_2;
    const nl_type_12 nl_call_19 = nl_fn_11(nl_actual_19_0);
    const nl_type_12 nl_actual_18_0 = nl_call_19;
    const size_t nl_member_23 = ((size_t)UINTMAX_C(9254));
    const nl_type_10 nl_product_21 = { .f0 = nl_member_23, };
    const nl_type_10 nl_actual_18_1 = nl_product_21;
    const size_t nl_actual_18_2 = ((size_t)UINTMAX_C(6501));
    const _Bool nl_actual_18_3 = nl_local_1;
    const nl_type_12 nl_call_18 = nl_fn_10(nl_actual_18_0, nl_actual_18_1, nl_actual_18_2, nl_actual_18_3);
    const nl_type_12 nl_local_13 = nl_call_18;
    (void)nl_local_13;
    const nl_type_12 nl_pattern_29 = nl_local_13;
    const nl_type_11 nl_local_14 = nl_pattern_29.f1;
    (void)nl_local_14;
    const uint8_t nl_local_15 = nl_pattern_29.f2;
    (void)nl_local_15;
    const size_t nl_local_16 = nl_pattern_29.f0;
    (void)nl_local_16;
    const nl_type_11 nl_pattern_34 = nl_local_14;
    const _Bool nl_local_17 = nl_pattern_34.f0;
    (void)nl_local_17;
    const size_t nl_local_18 = nl_local_2.f0;
    (void)nl_local_18;
    return;
}

int main(void)
{
    nl_fn_12();
    return 0;
}
