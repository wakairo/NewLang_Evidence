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
typedef struct { size_t f0; uint8_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 16 && _Alignof(nl_type_10) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 8, "NewLang nominal field layout");
typedef struct { _Bool f0; size_t f1; uint8_t f2; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 24 && _Alignof(nl_type_11) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f2) == 16, "NewLang nominal field layout");
static _Bool nl_fn_12(const _Bool nl_local_5);
static nl_type_11 nl_fn_11(const _Bool nl_local_3);
static void nl_fn_10(void);

static _Bool nl_fn_12(const _Bool nl_local_5)
{
    (void)nl_local_5;
    return nl_local_5;
}

static nl_type_11 nl_fn_11(const _Bool nl_local_3)
{
    (void)nl_local_3;
    const size_t nl_member_4 = ((size_t)UINTMAX_C(15));
    const uint8_t nl_member_6 = 87;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    nl_type_10 nl_local_4 = nl_product_2;
    (void)nl_local_4;
    _Bool nl_if_value_1_11;
    if (nl_local_3) {
        _Bool nl_loan_result_2;
        {
            size_t *const nl_local_5 = &nl_local_4.f0;
            const _Bool nl_binary_6 = ((size_t)UINTMAX_C(4)) <= ((size_t)UINTMAX_C(4));
            const _Bool nl_local_6 = nl_binary_6;
            (void)nl_local_6;
            const size_t nl_incoming_9 = ((size_t)UINTMAX_C(39));
            const size_t nl_replace_old_9 = *nl_local_5;
            *nl_local_5 = nl_incoming_9;
            (void)nl_replace_old_9;
            nl_loan_result_2 = nl_local_6;
        }
        nl_if_value_1_11 = nl_loan_result_2;
    } else {
        _Bool nl_loan_result_2;
        {
            size_t *const nl_local_5 = &nl_local_4.f0;
            const _Bool nl_binary_6 = ((size_t)UINTMAX_C(7)) <= ((size_t)UINTMAX_C(3));
            const _Bool nl_local_6 = nl_binary_6;
            (void)nl_local_6;
            const size_t nl_incoming_9 = ((size_t)UINTMAX_C(58));
            const size_t nl_replace_old_9 = *nl_local_5;
            *nl_local_5 = nl_incoming_9;
            (void)nl_replace_old_9;
            nl_loan_result_2 = nl_local_6;
        }
        nl_if_value_1_11 = nl_loan_result_2;
    }
    const _Bool nl_actual_9_0 = nl_if_value_1_11;
    const _Bool nl_call_9 = nl_fn_12(nl_actual_9_0);
    const _Bool nl_local_6 = nl_call_9;
    (void)nl_local_6;
    const _Bool nl_member_16 = nl_local_6;
    const size_t nl_member_18 = nl_local_4.f0;
    const uint8_t nl_member_20 = nl_local_4.f1;
    const nl_type_11 nl_product_14 = { .f0 = nl_member_16, .f1 = nl_member_18, .f2 = nl_member_20, };
    return nl_product_14;
}

static void nl_fn_10(void)
{
    const _Bool nl_binary_4 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(9));
    const _Bool nl_local_1 = nl_binary_4;
    (void)nl_local_1;
    const _Bool nl_binary_9 = ((size_t)UINTMAX_C(9)) < ((size_t)UINTMAX_C(2));
    const _Bool nl_local_2 = nl_binary_9;
    (void)nl_local_2;
    const _Bool nl_actual_12_0 = nl_local_1;
    const nl_type_11 nl_call_12 = nl_fn_11(nl_actual_12_0);
    (void)nl_call_12;
    const _Bool nl_actual_15_0 = nl_local_2;
    const nl_type_11 nl_call_15 = nl_fn_11(nl_actual_15_0);
    (void)nl_call_15;
    const _Bool nl_actual_18_0 = nl_local_1;
    const nl_type_11 nl_call_18 = nl_fn_11(nl_actual_18_0);
    (void)nl_call_18;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
