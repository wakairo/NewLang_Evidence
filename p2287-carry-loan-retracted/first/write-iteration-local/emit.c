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
    const uint8_t nl_local_1 = 17;
    (void)nl_local_1;
    size_t nl_loop_value_8;
    size_t nl_loop_carry_8 = ((size_t)UINTMAX_C(1));
    uint8_t nl_loop_carry_8_1 = nl_local_1;
    uint8_t nl_loop_carry_8_2 = 7;
    for (;;) {
        const size_t nl_local_2 = nl_loop_carry_8;
        (void)nl_local_2;
        const uint8_t nl_local_3 = nl_loop_carry_8_1;
        (void)nl_local_3;
        const uint8_t nl_local_4 = nl_loop_carry_8_2;
        (void)nl_local_4;
        const _Bool nl_binary_4 = nl_local_2 == ((size_t)UINTMAX_C(0));
        if (nl_binary_4) {
            nl_loop_value_8 = ((size_t)(nl_local_4));
            break;
        } else {
            const uint8_t nl_local_5 = nl_local_3;
            (void)nl_local_5;
            uint8_t nl_local_6 = nl_local_3;
            (void)nl_local_6;
            uint8_t nl_loan_result_8;
            {
                uint8_t *const nl_local_7 = &nl_local_6;
                (void)nl_local_7;
                const uint8_t nl_incoming_10 = 73;
                const uint8_t nl_replace_old_10 = *nl_local_7;
                *nl_local_7 = nl_incoming_10;
                nl_loan_result_8 = nl_replace_old_10;
            }
            const uint8_t nl_local_8 = nl_loan_result_8;
            (void)nl_local_8;
            const uint8_t nl_local_9 = nl_local_6;
            (void)nl_local_9;
            (void)nl_local_5;
            (void)nl_local_8;
            nl_loop_value_8 = ((size_t)(nl_local_9));
            break;
        }
    }
    const size_t nl_local_2 = nl_loop_value_8;
    (void)nl_local_2;
    const uint8_t nl_local_3 = nl_local_1;
    (void)nl_local_3;
    const uint8_t nl_member_16 = 39;
    const uint8_t nl_member_18 = 226;
    const nl_type_10 nl_product_14 = { .f0 = nl_member_16, .f1 = nl_member_18, };
    nl_type_10 nl_local_4 = nl_product_14;
    (void)nl_local_4;
    uint8_t nl_loan_result_21;
    {
        uint8_t *const nl_local_5 = &nl_local_4.f0;
        (void)nl_local_5;
        const uint8_t nl_incoming_23 = 171;
        const uint8_t nl_replace_old_23 = *nl_local_5;
        *nl_local_5 = nl_incoming_23;
        nl_loan_result_21 = nl_replace_old_23;
    }
    uint8_t nl_local_6 = nl_loan_result_21;
    (void)nl_local_6;
    const uint8_t nl_local_7 = nl_local_4.f0;
    (void)nl_local_7;
    const uint8_t nl_local_8 = nl_local_4.f1;
    (void)nl_local_8;
    (void)nl_local_2;
    (void)nl_local_3;
    (void)nl_local_6;
    (void)nl_local_7;
    (void)nl_local_8;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
