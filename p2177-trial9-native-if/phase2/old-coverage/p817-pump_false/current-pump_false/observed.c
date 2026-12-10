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
static uint8_t nl_fn_10(uint8_t *const nl_local_6, const uint8_t nl_local_7);
static void nl_fn_11(void);

static uint8_t nl_fn_10(uint8_t *const nl_local_6, const uint8_t nl_local_7)
{
    (void)nl_local_6;
    (void)nl_local_7;
    const uint8_t nl_incoming_2 = nl_local_7;
    const uint8_t nl_replace_old_2 = *nl_local_6;
    ++seen_changes;
    *nl_local_6 = nl_incoming_2;
    const uint8_t nl_local_8 = nl_replace_old_2;
    (void)nl_local_8;
    return nl_local_8;
}

static void nl_fn_11(void)
{
    const uint8_t nl_member_4 = 43;
    const uint8_t nl_member_6 = 198;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const uint8_t nl_member_11 = 17;
    const uint8_t nl_member_13 = 211;
    const nl_type_10 nl_product_9 = { .f0 = nl_member_11, .f1 = nl_member_13, };
    nl_type_10 nl_local_2 = nl_product_9;
    (void)nl_local_2;
    const size_t nl_local_3 = ((size_t)UINTMAX_C(14));
    (void)nl_local_3;
    const size_t nl_local_4 = ((size_t)UINTMAX_C(6));
    (void)nl_local_4;
    const _Bool nl_binary_24 = nl_local_3 < nl_local_4;
    uint8_t nl_if_value_1_25;
    if (nl_binary_24) {
        uint8_t nl_loan_result_2;
        {
            uint8_t *const nl_local_5 = &nl_local_1.f0;
            uint8_t *const nl_actual_4_0 = nl_local_5;
            const uint8_t nl_actual_4_1 = 73;
            const uint8_t nl_call_4 = nl_fn_10(nl_actual_4_0, nl_actual_4_1);
            nl_loan_result_2 = nl_call_4;
        }
        const uint8_t nl_local_9 = nl_loan_result_2;
        (void)nl_local_9;
        (void)nl_local_9;
        ++seen_exits;
        return;
    } else {
        uint8_t nl_loan_result_2;
        {
            uint8_t *const nl_local_5 = &nl_local_1.f0;
            uint8_t *const nl_actual_4_0 = nl_local_5;
            const uint8_t nl_actual_4_1 = 126;
            const uint8_t nl_call_4 = nl_fn_10(nl_actual_4_0, nl_actual_4_1);
            nl_loan_result_2 = nl_call_4;
        }
        nl_if_value_1_25 = nl_loan_result_2;
    }
    const uint8_t nl_local_9 = nl_if_value_1_25;
    (void)nl_local_9;
    const uint8_t nl_local_10 = nl_local_1.f0;
    (void)nl_local_10;
    uint8_t nl_loan_result_37;
    {
        uint8_t *const nl_local_11 = &nl_local_2.f1;
        uint8_t *const nl_actual_39_0 = nl_local_11;
        const uint8_t nl_actual_39_1 = nl_local_10;
        const uint8_t nl_call_39 = nl_fn_10(nl_actual_39_0, nl_actual_39_1);
        nl_loan_result_37 = nl_call_39;
    }
    const uint8_t nl_local_15 = nl_loan_result_37;
    (void)nl_local_15;
    const uint8_t nl_local_16 = nl_local_1.f1;
    (void)nl_local_16;
    const uint8_t nl_local_17 = nl_local_2.f1;
    (void)nl_local_17;
    const uint8_t nl_local_18 = nl_local_2.f0;
    (void)nl_local_18;
    (void)nl_local_9;
    (void)nl_local_10;
    (void)nl_local_15;
    (void)nl_local_16;
    (void)nl_local_17;
    (void)nl_local_18;
    if (nl_local_9 != 43) abort();
    if (nl_local_10 != 126) abort();
    if (nl_local_15 != 211) abort();
    if (nl_local_16 != 198) abort();
    if (nl_local_17 != 126) abort();
    if (nl_local_18 != 17) abort();
    return;
}

int main(void)
{
    nl_fn_11();
    if (seen_changes != 2 || seen_exits != 0) abort();
    return 0;
}
