#include <stdlib.h>
static unsigned seen_changes, seen_exits;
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
    const uint8_t nl_member_4 = 66;
    const uint8_t nl_member_6 = 192;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    size_t nl_loop_value_10;
    size_t nl_loop_carry_10 = ((size_t)UINTMAX_C(2));
    for (;;) {
        const size_t nl_local_2 = nl_loop_carry_10;
        (void)nl_local_2;
        const _Bool nl_binary_4 = nl_local_2 < ((size_t)UINTMAX_C(12));
        if (nl_binary_4) {
            const size_t nl_binary_4 = nl_local_2 + ((size_t)UINTMAX_C(4));
            const size_t nl_loop_next_5_0 = nl_binary_4;
            nl_loop_carry_10 = nl_loop_next_5_0;
            continue;
        } else {
            nl_loop_value_10 = nl_local_2;
            break;
        }
    }
    const size_t nl_local_2 = nl_loop_value_10;
    (void)nl_local_2;
    const size_t nl_local_3 = nl_local_2;
    (void)nl_local_3;
    const _Bool nl_binary_18 = nl_local_3 < ((size_t)UINTMAX_C(15));
    const _Bool nl_local_4 = nl_binary_18;
    (void)nl_local_4;
    uint8_t nl_if_value_1_22;
    if (nl_local_4) {
        uint8_t nl_loan_result_2;
        {
            uint8_t *const nl_local_5 = &nl_local_1.f0;
            (void)nl_local_5;
            const uint8_t nl_incoming_4 = 137;
            const uint8_t nl_replace_old_4 = *nl_local_5;
            ++seen_changes;
            *nl_local_5 = nl_incoming_4;
            nl_loan_result_2 = nl_replace_old_4;
        }
        nl_if_value_1_22 = nl_loan_result_2;
    } else {
        uint8_t nl_loan_result_2;
        {
            uint8_t *const nl_local_5 = &nl_local_1.f1;
            (void)nl_local_5;
            const uint8_t nl_incoming_4 = 23;
            const uint8_t nl_replace_old_4 = *nl_local_5;
            ++seen_changes;
            *nl_local_5 = nl_incoming_4;
            nl_loan_result_2 = nl_replace_old_4;
        }
        nl_if_value_1_22 = nl_loan_result_2;
    }
    const uint8_t nl_local_5 = nl_if_value_1_22;
    (void)nl_local_5;
    const uint8_t nl_local_6 = nl_local_1.f0;
    (void)nl_local_6;
    const uint8_t nl_local_7 = nl_local_1.f1;
    (void)nl_local_7;
    const uint8_t nl_local_8 = nl_local_5;
    (void)nl_local_8;
    if (nl_local_2 != 14) abort();
    if (nl_local_3 != 14) abort();
    if (nl_local_4 != 1) abort();
    if (nl_local_5 != 66) abort();
    if (nl_local_6 != 137) abort();
    if (nl_local_7 != 192) abort();
    if (nl_local_8 != 66) abort();
    return;
}

int main(void)
{
    nl_fn_10();
    if (seen_changes != 1 || seen_exits != 0) abort();
    return 0;
}
