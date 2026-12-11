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
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    const size_t nl_local_1 = ((size_t)UINTMAX_C(6));
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(16));
    (void)nl_local_2;
    const uint8_t nl_member_10 = 14;
    const uint8_t nl_member_12 = 181;
    const nl_type_10 nl_product_8 = { .f0 = nl_member_10, .f1 = nl_member_12, };
    nl_type_10 nl_local_3 = nl_product_8;
    (void)nl_local_3;
    const uint8_t nl_member_17 = 33;
    const uint8_t nl_member_19 = 207;
    const nl_type_10 nl_product_15 = { .f0 = nl_member_17, .f1 = nl_member_19, };
    nl_type_10 nl_local_4 = nl_product_15;
    (void)nl_local_4;
    const _Bool nl_binary_24 = nl_local_1 < nl_local_2;
    const _Bool nl_local_5 = nl_binary_24;
    (void)nl_local_5;
    uint8_t nl_if_value_1_28;
    if (nl_local_5) {
        const uint8_t nl_local_6 = 72;
        (void)nl_local_6;
        const uint8_t nl_local_7 = nl_local_6;
        (void)nl_local_7;
        nl_if_value_1_28 = nl_local_7;
    } else {
        nl_if_value_1_28 = 8;
    }
    const uint8_t nl_local_6 = nl_if_value_1_28;
    (void)nl_local_6;
    uint8_t nl_loan_result_31;
    {
        uint8_t *const nl_local_7 = &nl_local_3.f0;
        const uint8_t nl_incoming_33 = nl_local_6;
        const uint8_t nl_replace_old_33 = *nl_local_7;
        *nl_local_7 = nl_incoming_33;
        nl_loan_result_31 = nl_replace_old_33;
    }
    const uint8_t nl_local_8 = nl_loan_result_31;
    (void)nl_local_8;
    const size_t nl_local_9 = ((size_t)UINTMAX_C(16));
    (void)nl_local_9;
    const size_t nl_local_10 = ((size_t)UINTMAX_C(16));
    (void)nl_local_10;
    const _Bool nl_binary_46 = nl_local_9 < nl_local_10;
    const _Bool nl_local_11 = nl_binary_46;
    (void)nl_local_11;
    uint8_t nl_if_value_1_50;
    if (nl_local_11) {
        nl_if_value_1_50 = 91;
    } else {
        nl_if_value_1_50 = nl_local_8;
    }
    const uint8_t nl_local_12 = nl_if_value_1_50;
    (void)nl_local_12;
    uint8_t nl_loan_result_53;
    {
        uint8_t *const nl_local_13 = &nl_local_4.f0;
        const uint8_t nl_incoming_55 = nl_local_12;
        const uint8_t nl_replace_old_55 = *nl_local_13;
        *nl_local_13 = nl_incoming_55;
        nl_loan_result_53 = nl_replace_old_55;
    }
    const uint8_t nl_local_14 = nl_loan_result_53;
    (void)nl_local_14;
    const uint8_t nl_local_15 = nl_local_3.f0;
    (void)nl_local_15;
    const uint8_t nl_local_16 = nl_local_3.f1;
    (void)nl_local_16;
    const uint8_t nl_local_17 = nl_local_4.f0;
    (void)nl_local_17;
    const uint8_t nl_local_18 = nl_local_4.f1;
    (void)nl_local_18;
    (void)nl_local_8;
    (void)nl_local_14;
    (void)nl_local_15;
    (void)nl_local_16;
    (void)nl_local_17;
    (void)nl_local_18;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
