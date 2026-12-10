#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { uint8_t f0; uint8_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 1, "NewLang nominal field layout");
typedef struct { uint8_t f0; uint8_t f1; uint8_t f2; uint8_t f3; uint8_t f4; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 5 && _Alignof(nl_type_11) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 1, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f2) == 2, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f3) == 3, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f4) == 4, "NewLang nominal field layout");
static nl_type_11 nl_fn_11(const _Bool nl_local_3);
static void nl_fn_10(void);

static nl_type_11 nl_fn_11(const _Bool nl_local_3)
{
    (void)nl_local_3;
    const uint8_t nl_member_4 = 12;
    const uint8_t nl_member_6 = 94;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    nl_type_10 nl_local_4 = nl_product_2;
    (void)nl_local_4;
    const nl_type_10 nl_local_5 = nl_local_4;
    (void)nl_local_5;
    uint8_t nl_if_value_1_13;
    if (nl_local_3) {
        uint8_t nl_loan_result_2;
        {
            uint8_t *const nl_local_6 = &nl_local_4.f0;
            const uint8_t nl_incoming_4 = 61;
            const uint8_t nl_replace_old_4 = *nl_local_6;
            *nl_local_6 = nl_incoming_4;
            nl_loan_result_2 = nl_replace_old_4;
        }
        (void)nl_loan_result_2;
        const uint8_t nl_member_10 = nl_local_4.f0;
        const uint8_t nl_member_12 = 1;
        const uint8_t nl_member_14 = nl_local_4.f0;
        const uint8_t nl_member_16 = nl_local_4.f1;
        const uint8_t nl_member_18 = nl_local_5.f0;
        const nl_type_11 nl_product_8 = { .f0 = nl_member_10, .f1 = nl_member_12, .f2 = nl_member_14, .f3 = nl_member_16, .f4 = nl_member_18, };
        return nl_product_8;
    } else {
        uint8_t nl_loan_result_2;
        {
            uint8_t *const nl_local_6 = &nl_local_4.f0;
            const uint8_t nl_incoming_4 = 42;
            const uint8_t nl_replace_old_4 = *nl_local_6;
            *nl_local_6 = nl_incoming_4;
            nl_loan_result_2 = nl_replace_old_4;
        }
        (void)nl_loan_result_2;
        nl_if_value_1_13 = 29;
    }
    const uint8_t nl_local_7 = nl_if_value_1_13;
    (void)nl_local_7;
    const uint8_t nl_local_8 = nl_local_7;
    (void)nl_local_8;
    uint8_t nl_loan_result_27;
    {
        uint8_t *const nl_local_9 = &nl_local_4.f0;
        const uint8_t nl_incoming_29 = 77;
        const uint8_t nl_replace_old_29 = *nl_local_9;
        *nl_local_9 = nl_incoming_29;
        nl_loan_result_27 = nl_replace_old_29;
    }
    (void)nl_loan_result_27;
    const uint8_t nl_member_35 = nl_local_8;
    const uint8_t nl_member_37 = 2;
    const uint8_t nl_member_39 = nl_local_4.f0;
    const uint8_t nl_member_41 = nl_local_4.f1;
    const uint8_t nl_member_43 = nl_local_5.f0;
    const nl_type_11 nl_product_33 = { .f0 = nl_member_35, .f1 = nl_member_37, .f2 = nl_member_39, .f3 = nl_member_41, .f4 = nl_member_43, };
    return nl_product_33;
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
