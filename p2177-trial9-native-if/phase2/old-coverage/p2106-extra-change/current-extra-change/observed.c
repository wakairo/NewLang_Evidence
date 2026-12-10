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
static _Bool nl_fn_11(const size_t nl_local_8, const size_t nl_local_9);
static void nl_fn_10(void);

static _Bool nl_fn_11(const size_t nl_local_8, const size_t nl_local_9)
{
    (void)nl_local_8;
    (void)nl_local_9;
    const _Bool nl_binary_4 = nl_local_8 < nl_local_9;
    const _Bool nl_local_10 = nl_binary_4;
    (void)nl_local_10;
    return nl_local_10;
}

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 41;
    const uint8_t nl_member_6 = 207;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(146));
    (void)nl_local_2;
    const size_t nl_local_3 = ((size_t)UINTMAX_C(129));
    (void)nl_local_3;
    const size_t nl_binary_17 = nl_local_2 - nl_local_3;
    const size_t nl_local_4 = nl_binary_17;
    (void)nl_local_4;
    const size_t nl_local_5 = ((size_t)UINTMAX_C(23));
    (void)nl_local_5;
    const size_t nl_local_6 = ((size_t)UINTMAX_C(7));
    (void)nl_local_6;
    const size_t nl_binary_28 = nl_local_5 - nl_local_6;
    const size_t nl_local_7 = nl_binary_28;
    (void)nl_local_7;
    const size_t nl_actual_31_0 = nl_local_4;
    const size_t nl_actual_31_1 = nl_local_7;
    const _Bool nl_call_31 = nl_fn_11(nl_actual_31_0, nl_actual_31_1);
    const _Bool nl_local_11 = nl_call_31;
    (void)nl_local_11;
    const _Bool nl_local_12 = nl_local_11;
    (void)nl_local_12;
    uint8_t nl_if_value_1_40;
    if (nl_local_12) {
        const uint8_t nl_local_13 = nl_local_1.f0;
        (void)nl_local_13;
        const uint8_t nl_local_14 = nl_local_1.f1;
        (void)nl_local_14;
        (void)nl_local_13;
        (void)nl_local_14;
        ++seen_exits;
        return;
    } else {
        uint8_t nl_loan_result_2;
        {
            uint8_t *const nl_local_13 = &nl_local_1.f0;
            const uint8_t nl_incoming_4 = 146;
            const uint8_t nl_replace_old_4 = *nl_local_13;
            ++seen_changes;
            *nl_local_13 = nl_incoming_4;
            nl_loan_result_2 = nl_replace_old_4;
        }
        (void)nl_loan_result_2;
        uint8_t nl_loan_result_8;
        {
            uint8_t *const nl_local_14 = &nl_local_1.f0;
            const uint8_t nl_incoming_10 = 146;
            const uint8_t nl_replace_old_10 = *nl_local_14;
            ++seen_changes;
            *nl_local_14 = nl_incoming_10;
            nl_loan_result_8 = nl_replace_old_10;
        }
        nl_if_value_1_40 = nl_loan_result_8;
    }
    const uint8_t nl_local_15 = nl_if_value_1_40;
    (void)nl_local_15;
    const uint8_t nl_local_16 = nl_local_1.f0;
    (void)nl_local_16;
    const uint8_t nl_local_17 = nl_local_1.f1;
    (void)nl_local_17;
    (void)nl_local_15;
    (void)nl_local_16;
    (void)nl_local_17;
    if (nl_local_15 != 146) abort();
    if (nl_local_16 != 146) abort();
    if (nl_local_17 != 207) abort();
    return;
}

int main(void)
{
    nl_fn_10();
    if (seen_changes != 2 || seen_exits != 0) abort();
    return 0;
}
