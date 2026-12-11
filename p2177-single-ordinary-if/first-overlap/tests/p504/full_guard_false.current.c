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
    const size_t nl_local_1 = ((size_t)UINTMAX_C(2));
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(3));
    (void)nl_local_2;
    const _Bool nl_binary_10 = nl_local_1 == nl_local_2;
    const _Bool nl_local_3 = nl_binary_10;
    (void)nl_local_3;
    const uint8_t nl_member_15 = 0;
    const uint8_t nl_member_17 = 9;
    const nl_type_10 nl_product_13 = { .f0 = nl_member_15, .f1 = nl_member_17, };
    nl_type_10 nl_local_4 = nl_product_13;
    (void)nl_local_4;
    if (nl_local_3) {
        uint8_t nl_loan_result_2;
        {
            uint8_t *const nl_local_5 = &nl_local_4.f0;
            const uint8_t nl_incoming_4 = 7;
            const uint8_t nl_replace_old_4 = *nl_local_5;
            *nl_local_5 = nl_incoming_4;
            nl_loan_result_2 = nl_replace_old_4;
        }
        const uint8_t nl_local_6 = nl_loan_result_2;
        (void)nl_local_6;
        (void)nl_local_6;
    } else {
        uint8_t nl_loan_result_2;
        {
            uint8_t *const nl_local_5 = &nl_local_4.f0;
            const uint8_t nl_incoming_4 = 8;
            const uint8_t nl_replace_old_4 = *nl_local_5;
            *nl_local_5 = nl_incoming_4;
            nl_loan_result_2 = nl_replace_old_4;
        }
        const uint8_t nl_local_6 = nl_loan_result_2;
        (void)nl_local_6;
        (void)nl_local_6;
    }
    const uint8_t nl_local_5 = nl_local_4.f0;
    (void)nl_local_5;
    (void)nl_local_5;
    const uint8_t nl_local_6 = nl_local_4.f1;
    (void)nl_local_6;
    (void)nl_local_6;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
