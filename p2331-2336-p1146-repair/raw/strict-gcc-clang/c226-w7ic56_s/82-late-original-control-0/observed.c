#include <stdio.h>
static unsigned selector_calls;
#include <stdlib.h>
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
static uint8_t nl_fn_10(const size_t nl_local_4);
static void nl_fn_11(void);

static uint8_t nl_fn_10(const size_t nl_local_4)
{
    if (nl_local_4 != 13) abort();
    ++selector_calls;
    (void)nl_local_4;
    const _Bool nl_binary_4 = nl_local_4 < ((size_t)UINTMAX_C(14));
    uint8_t nl_if_value_1_5;
    if (nl_binary_4) {
        nl_if_value_1_5 = 119;
    } else {
        nl_if_value_1_5 = 47;
    }
    return nl_if_value_1_5;
}

static void nl_fn_11(void)
{
    size_t nl_loop_value_3;
    size_t nl_loop_carry_3 = ((size_t)UINTMAX_C(1));
    for (;;) {
        const size_t nl_local_1 = nl_loop_carry_3;
        (void)nl_local_1;
        const _Bool nl_binary_4 = nl_local_1 < ((size_t)UINTMAX_C(10));
        if (nl_binary_4) {
            const size_t nl_binary_4 = nl_local_1 + ((size_t)UINTMAX_C(4));
            const size_t nl_loop_next_5_0 = nl_binary_4;
            nl_loop_carry_3 = nl_loop_next_5_0;
            continue;
        } else {
            nl_loop_value_3 = nl_local_1;
            break;
        }
    }
    const size_t nl_local_1 = nl_loop_value_3;
    if (nl_local_1 != 13) abort();
    (void)nl_local_1;
    const uint8_t nl_member_8 = 72;
    const uint8_t nl_member_10 = 203;
    const nl_type_10 nl_product_6 = { .f0 = nl_member_8, .f1 = nl_member_10, };
    nl_type_10 nl_local_2 = nl_product_6;
    if (nl_local_2.f0 != 72 || nl_local_2.f1 != 203) abort();
    (void)nl_local_2;
    const size_t nl_local_3 = nl_local_1;
    if (nl_local_3 != 13) abort();
    (void)nl_local_3;
    const size_t nl_actual_16_0 = nl_local_3;
    const uint8_t nl_call_16 = nl_fn_10(nl_actual_16_0);
    const uint8_t nl_local_5 = nl_call_16;
    if (nl_local_5 != 119) abort();
    (void)nl_local_5;
    uint8_t nl_loan_result_20;
    {
        uint8_t *const nl_local_6 = &nl_local_2.f0;
        (void)nl_local_6;
        const uint8_t nl_incoming_22 = nl_local_5;
        const uint8_t nl_replace_old_22 = *nl_local_6;
        if (nl_local_6 != &nl_local_2.f0 || nl_replace_old_22 != 72 || nl_local_2.f0 != 72 || nl_local_2.f1 != 203) abort();
        *nl_local_6 = nl_incoming_22;
        if (nl_local_2.f0 != 119 || nl_local_2.f1 != 203) abort();
        nl_loan_result_20 = nl_replace_old_22;
    }
    const uint8_t nl_local_7 = nl_loan_result_20;
    if (nl_local_7 != 72) abort();
    (void)nl_local_7;
    const uint8_t nl_local_8 = nl_local_2.f0;
    if (nl_local_8 != 119) abort();
    (void)nl_local_8;
    const uint8_t nl_local_9 = nl_local_2.f1;
    if (nl_local_9 != 203) abort();
    (void)nl_local_9;
    const uint8_t nl_local_10 = nl_local_7;
    if (nl_local_10 != 72) abort();
    (void)nl_local_10;
    if (selector_calls != 1) abort();
    printf("amount=%zu argument=%zu incoming=%u old=%u current=%u sibling=%u old_copy=%u calls=%u\n", nl_local_1, nl_local_3, (unsigned)nl_local_5, (unsigned)nl_local_7, (unsigned)nl_local_8, (unsigned)nl_local_9, (unsigned)nl_local_10, selector_calls);
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
