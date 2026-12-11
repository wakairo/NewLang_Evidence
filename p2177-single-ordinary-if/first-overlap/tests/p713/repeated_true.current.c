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
    const uint8_t nl_member_4 = 72;
    const uint8_t nl_member_6 = 11;
    const nl_type_10 nl_product_2 = { .f1 = nl_member_4, .f0 = nl_member_6, };
    nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(2));
    (void)nl_local_2;
    const size_t nl_local_3 = ((size_t)UINTMAX_C(5));
    (void)nl_local_3;
    const _Bool nl_binary_17 = nl_local_2 < nl_local_3;
    uint8_t nl_if_value_1_18;
    if (nl_binary_17) {
        uint8_t nl_loan_result_2;
        {
            uint8_t *const nl_local_4 = &nl_local_1.f1;
            const uint8_t nl_incoming_4 = 9;
            const uint8_t nl_replace_old_4 = *nl_local_4;
            *nl_local_4 = nl_incoming_4;
            nl_loan_result_2 = nl_replace_old_4;
        }
        const uint8_t nl_local_5 = nl_loan_result_2;
        (void)nl_local_5;
        const uint8_t nl_local_6 = nl_local_1.f1;
        (void)nl_local_6;
        uint8_t nl_loan_result_12;
        {
            uint8_t *const nl_local_7 = &nl_local_1.f1;
            const uint8_t nl_incoming_14 = nl_local_5;
            const uint8_t nl_replace_old_14 = *nl_local_7;
            *nl_local_7 = nl_incoming_14;
            nl_loan_result_12 = nl_replace_old_14;
        }
        const uint8_t nl_local_8 = nl_loan_result_12;
        (void)nl_local_8;
        (void)nl_local_6;
        nl_if_value_1_18 = nl_local_8;
    } else {
        uint8_t nl_loan_result_2;
        {
            uint8_t *const nl_local_4 = &nl_local_1.f1;
            const uint8_t nl_incoming_4 = 240;
            const uint8_t nl_replace_old_4 = *nl_local_4;
            *nl_local_4 = nl_incoming_4;
            nl_loan_result_2 = nl_replace_old_4;
        }
        const uint8_t nl_local_5 = nl_loan_result_2;
        (void)nl_local_5;
        uint8_t nl_loan_result_9;
        {
            uint8_t *const nl_local_6 = &nl_local_1.f1;
            const uint8_t nl_incoming_11 = 61;
            const uint8_t nl_replace_old_11 = *nl_local_6;
            *nl_local_6 = nl_incoming_11;
            nl_loan_result_9 = nl_replace_old_11;
        }
        const uint8_t nl_local_7 = nl_loan_result_9;
        (void)nl_local_7;
        (void)nl_local_5;
        nl_if_value_1_18 = nl_local_7;
    }
    const uint8_t nl_local_4 = nl_if_value_1_18;
    (void)nl_local_4;
    const uint8_t nl_local_5 = nl_local_1.f1;
    (void)nl_local_5;
    const uint8_t nl_local_6 = nl_local_1.f0;
    (void)nl_local_6;
    (void)nl_local_4;
    (void)nl_local_5;
    (void)nl_local_6;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
