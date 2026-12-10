#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { size_t f0; uint8_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 16 && _Alignof(nl_type_10) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 8, "NewLang nominal field layout");
typedef struct { uint8_t f0; size_t f1; uint8_t f2; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 24 && _Alignof(nl_type_11) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f2) == 16, "NewLang nominal field layout");
static _Bool nl_fn_10(size_t *const nl_local_6, const _Bool nl_local_7);
static nl_type_11 nl_fn_12(const _Bool nl_local_3);
static void nl_fn_11(void);

static _Bool nl_fn_10(size_t *const nl_local_6, const _Bool nl_local_7)
{
    (void)nl_local_6;
    (void)nl_local_7;
    const size_t nl_incoming_2 = ((size_t)UINTMAX_C(73));
    const size_t nl_replace_old_2 = *nl_local_6;
    *nl_local_6 = nl_incoming_2;
    const size_t nl_local_8 = nl_replace_old_2;
    (void)nl_local_8;
    const _Bool nl_binary_9 = nl_local_8 < ((size_t)UINTMAX_C(50));
    if (nl_binary_9) {
        const size_t nl_incoming_2 = ((size_t)UINTMAX_C(71));
        const size_t nl_replace_old_2 = *nl_local_6;
        *nl_local_6 = nl_incoming_2;
        (void)nl_replace_old_2;
    } else {
        const size_t nl_incoming_2 = ((size_t)UINTMAX_C(92));
        const size_t nl_replace_old_2 = *nl_local_6;
        *nl_local_6 = nl_incoming_2;
        (void)nl_replace_old_2;
    }
    return nl_local_7;
}

static nl_type_11 nl_fn_12(const _Bool nl_local_3)
{
    (void)nl_local_3;
    const size_t nl_member_4 = ((size_t)UINTMAX_C(11));
    const uint8_t nl_member_6 = 91;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    nl_type_10 nl_local_4 = nl_product_2;
    (void)nl_local_4;
    _Bool nl_loan_result_9;
    {
        size_t *const nl_local_5 = &nl_local_4.f0;
        size_t *const nl_actual_11_0 = nl_local_5;
        const _Bool nl_actual_11_1 = nl_local_3;
        const _Bool nl_call_11 = nl_fn_10(nl_actual_11_0, nl_actual_11_1);
        nl_loan_result_9 = nl_call_11;
    }
    uint8_t nl_if_value_1_14;
    if (nl_loan_result_9) {
        nl_if_value_1_14 = 41;
    } else {
        nl_if_value_1_14 = 59;
    }
    const uint8_t nl_local_9 = nl_if_value_1_14;
    (void)nl_local_9;
    const uint8_t nl_member_19 = nl_local_9;
    const size_t nl_member_21 = nl_local_4.f0;
    const uint8_t nl_member_23 = nl_local_4.f1;
    const nl_type_11 nl_product_17 = { .f0 = nl_member_19, .f1 = nl_member_21, .f2 = nl_member_23, };
    return nl_product_17;
}

static void nl_fn_11(void)
{
    const _Bool nl_binary_4 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(9));
    const _Bool nl_local_1 = nl_binary_4;
    (void)nl_local_1;
    const _Bool nl_binary_9 = ((size_t)UINTMAX_C(9)) < ((size_t)UINTMAX_C(2));
    const _Bool nl_local_2 = nl_binary_9;
    (void)nl_local_2;
    const _Bool nl_actual_12_0 = nl_local_1;
    const nl_type_11 nl_call_12 = nl_fn_12(nl_actual_12_0);
    (void)nl_call_12;
    const _Bool nl_actual_15_0 = nl_local_2;
    const nl_type_11 nl_call_15 = nl_fn_12(nl_actual_15_0);
    (void)nl_call_15;
    const _Bool nl_actual_18_0 = nl_local_1;
    const nl_type_11 nl_call_18 = nl_fn_12(nl_actual_18_0);
    (void)nl_call_18;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
