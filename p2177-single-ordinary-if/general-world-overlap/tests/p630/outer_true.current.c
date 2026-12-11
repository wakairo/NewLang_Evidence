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
    const size_t nl_local_1 = ((size_t)UINTMAX_C(21));
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(45));
    (void)nl_local_2;
    const uint8_t nl_member_10 = 18;
    const uint8_t nl_member_12 = 209;
    const nl_type_10 nl_product_8 = { .f0 = nl_member_10, .f1 = nl_member_12, };
    nl_type_10 nl_local_3 = nl_product_8;
    (void)nl_local_3;
    const uint8_t nl_local_4 = 83;
    (void)nl_local_4;
    const _Bool nl_binary_20 = nl_local_1 < nl_local_2;
    const _Bool nl_local_5 = nl_binary_20;
    (void)nl_local_5;
    uint8_t nl_if_value_1_24;
    if (nl_local_5) {
        const uint8_t nl_local_6 = nl_local_4;
        (void)nl_local_6;
        nl_if_value_1_24 = nl_local_6;
    } else {
        nl_if_value_1_24 = 24;
    }
    const uint8_t nl_local_6 = nl_if_value_1_24;
    (void)nl_local_6;
    uint8_t nl_loan_result_27;
    {
        uint8_t *const nl_local_7 = &nl_local_3.f0;
        const uint8_t nl_incoming_29 = nl_local_6;
        const uint8_t nl_replace_old_29 = *nl_local_7;
        *nl_local_7 = nl_incoming_29;
        nl_loan_result_27 = nl_replace_old_29;
    }
    const uint8_t nl_local_8 = nl_loan_result_27;
    (void)nl_local_8;
    const uint8_t nl_local_9 = nl_local_3.f0;
    (void)nl_local_9;
    const uint8_t nl_local_10 = nl_local_3.f1;
    (void)nl_local_10;
    (void)nl_local_8;
    (void)nl_local_9;
    (void)nl_local_10;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
