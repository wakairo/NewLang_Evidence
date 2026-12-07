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
typedef struct { uint8_t f0; size_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 16 && _Alignof(nl_type_10) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 8, "NewLang nominal field layout");
typedef struct { size_t f0; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 8 && _Alignof(nl_type_11) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
typedef struct { uint8_t f0; size_t f1; _Bool f2; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 24 && _Alignof(nl_type_12) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f2) == 16, "NewLang nominal field layout");
typedef struct { nl_type_12 f0; nl_type_10 f1; nl_type_11 f2; } nl_type_13;
_Static_assert(sizeof(nl_type_13) == 48 && _Alignof(nl_type_13) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_13, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_13, f1) == 24, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_13, f2) == 40, "NewLang nominal field layout");
static nl_type_12 nl_fn_10(const nl_type_12 nl_local_6);
static nl_type_13 nl_fn_12(nl_type_12 nl_local_7, nl_type_10 nl_local_8, const _Bool nl_local_9);
static void nl_fn_11(void);

static nl_type_12 nl_fn_10(const nl_type_12 nl_local_6)
{
    (void)nl_local_6;
    return nl_local_6;
}

static nl_type_13 nl_fn_12(nl_type_12 nl_local_7, nl_type_10 nl_local_8, const _Bool nl_local_9)
{
    (void)nl_local_7;
    (void)nl_local_8;
    (void)nl_local_9;
    const size_t nl_local_10 = nl_local_8.f1;
    (void)nl_local_10;
    size_t nl_loan_result_5;
    {
        size_t *const nl_local_11 = &nl_local_7.f1;
        const size_t nl_incoming_7 = nl_local_10;
        const size_t nl_replace_old_7 = *nl_local_11;
        *nl_local_11 = nl_incoming_7;
        nl_loan_result_5 = nl_replace_old_7;
    }
    const size_t nl_local_12 = nl_loan_result_5;
    (void)nl_local_12;
    size_t nl_loan_result_12;
    {
        size_t *const nl_local_13 = &nl_local_8.f1;
        const size_t nl_incoming_14 = nl_local_12;
        const size_t nl_replace_old_14 = *nl_local_13;
        *nl_local_13 = nl_incoming_14;
        nl_loan_result_12 = nl_replace_old_14;
    }
    const size_t nl_local_14 = nl_loan_result_12;
    (void)nl_local_14;
    const size_t nl_local_15 = nl_local_8.f1;
    (void)nl_local_15;
    const size_t nl_member_25 = nl_local_15;
    const nl_type_11 nl_product_23 = { .f0 = nl_member_25, };
    const nl_type_11 nl_member_26 = nl_product_23;
    const nl_type_10 nl_member_28 = nl_local_8;
    const _Bool nl_member_31 = nl_local_9;
    const size_t nl_member_33 = nl_local_7.f1;
    const uint8_t nl_member_35 = nl_local_7.f0;
    const nl_type_12 nl_product_29 = { .f2 = nl_member_31, .f1 = nl_member_33, .f0 = nl_member_35, };
    const nl_type_12 nl_member_36 = nl_product_29;
    const nl_type_13 nl_product_22 = { .f2 = nl_member_26, .f1 = nl_member_28, .f0 = nl_member_36, };
    return nl_product_22;
}

static void nl_fn_11(void)
{
    const size_t nl_local_1 = ((size_t)UINTMAX_C(1));
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(2));
    (void)nl_local_2;
    const _Bool nl_binary_10 = nl_local_1 < nl_local_2;
    const _Bool nl_local_3 = nl_binary_10;
    (void)nl_local_3;
    const _Bool nl_member_15 = nl_local_3;
    const size_t nl_member_17 = ((size_t)UINTMAX_C(513));
    const uint8_t nl_member_19 = 201;
    const nl_type_12 nl_product_13 = { .f2 = nl_member_15, .f1 = nl_member_17, .f0 = nl_member_19, };
    const nl_type_12 nl_local_4 = nl_product_13;
    (void)nl_local_4;
    const size_t nl_member_24 = ((size_t)UINTMAX_C(759));
    const uint8_t nl_member_26 = 19;
    const nl_type_10 nl_product_22 = { .f1 = nl_member_24, .f0 = nl_member_26, };
    const nl_type_10 nl_local_5 = nl_product_22;
    (void)nl_local_5;
    const nl_type_12 nl_actual_30_0 = nl_local_4;
    const nl_type_12 nl_call_30 = nl_fn_10(nl_actual_30_0);
    const nl_type_12 nl_actual_29_0 = nl_call_30;
    const nl_type_10 nl_actual_29_1 = nl_local_5;
    const _Bool nl_actual_29_2 = nl_local_3;
    const nl_type_13 nl_call_29 = nl_fn_12(nl_actual_29_0, nl_actual_29_1, nl_actual_29_2);
    const nl_type_13 nl_local_16 = nl_call_29;
    (void)nl_local_16;
    const nl_type_13 nl_pattern_37 = nl_local_16;
    const nl_type_10 nl_local_17 = nl_pattern_37.f1;
    (void)nl_local_17;
    const nl_type_11 nl_local_18 = nl_pattern_37.f2;
    (void)nl_local_18;
    const nl_type_12 nl_local_19 = nl_pattern_37.f0;
    (void)nl_local_19;
    const nl_type_10 nl_pattern_42 = nl_local_17;
    const size_t nl_local_20 = nl_pattern_42.f1;
    (void)nl_local_20;
    const uint8_t nl_local_21 = nl_pattern_42.f0;
    (void)nl_local_21;
    const size_t nl_local_22 = nl_local_4.f1;
    (void)nl_local_22;
    const size_t nl_local_23 = nl_local_5.f1;
    (void)nl_local_23;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
