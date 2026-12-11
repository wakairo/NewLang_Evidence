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
static uint8_t nl_fn_12(const size_t nl_local_3);
static uint8_t nl_fn_10(uint8_t *const nl_local_6, const uint8_t nl_local_7);
static void nl_fn_11(void);

static uint8_t nl_fn_12(const size_t nl_local_3)
{
    (void)nl_local_3;
    const _Bool nl_binary_4 = nl_local_3 < ((size_t)UINTMAX_C(4096));
    uint8_t nl_if_value_1_5;
    if (nl_binary_4) {
        nl_if_value_1_5 = 41;
    } else {
        nl_if_value_1_5 = 97;
    }
    return nl_if_value_1_5;
}

static uint8_t nl_fn_10(uint8_t *const nl_local_6, const uint8_t nl_local_7)
{
    (void)nl_local_6;
    (void)nl_local_7;
    const uint8_t nl_incoming_2 = nl_local_7;
    const uint8_t nl_replace_old_2 = *nl_local_6;
    *nl_local_6 = nl_incoming_2;
    const uint8_t nl_local_8 = nl_replace_old_2;
    (void)nl_local_8;
    const uint8_t nl_incoming_7 = nl_local_7;
    const uint8_t nl_replace_old_7 = *nl_local_6;
    *nl_local_6 = nl_incoming_7;
    const uint8_t nl_local_9 = nl_replace_old_7;
    (void)nl_local_9;
    return nl_local_8;
}

static void nl_fn_11(void)
{
    const uint8_t nl_member_4 = 11;
    const uint8_t nl_member_6 = 213;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(65472));
    (void)nl_local_2;
    const size_t nl_actual_12_0 = nl_local_2;
    const uint8_t nl_call_12 = nl_fn_12(nl_actual_12_0);
    const uint8_t nl_local_4 = nl_call_12;
    (void)nl_local_4;
    uint8_t nl_loan_result_16;
    {
        uint8_t *const nl_local_5 = &nl_local_1.f0;
        uint8_t *const nl_actual_18_0 = nl_local_5;
        const uint8_t nl_actual_18_1 = nl_local_4;
        const uint8_t nl_call_18 = nl_fn_10(nl_actual_18_0, nl_actual_18_1);
        nl_loan_result_16 = nl_call_18;
    }
    const uint8_t nl_local_10 = nl_loan_result_16;
    (void)nl_local_10;
    const uint8_t nl_local_11 = nl_local_1.f0;
    (void)nl_local_11;
    const uint8_t nl_local_12 = nl_local_1.f1;
    (void)nl_local_12;
    const uint8_t nl_local_13 = nl_local_10;
    (void)nl_local_13;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
