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
static _Bool nl_fn_10(const size_t nl_local_7, const size_t nl_local_8);
static void nl_fn_11(void);

static _Bool nl_fn_10(const size_t nl_local_7, const size_t nl_local_8)
{
    (void)nl_local_7;
    (void)nl_local_8;
    const _Bool nl_binary_4 = nl_local_7 < nl_local_8;
    const _Bool nl_local_9 = nl_binary_4;
    (void)nl_local_9;
    return nl_local_9;
}

static void nl_fn_11(void)
{
    const uint8_t nl_member_4 = 57;
    const uint8_t nl_member_6 = 218;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const uint8_t nl_member_11 = 57;
    const uint8_t nl_member_13 = 218;
    const nl_type_10 nl_product_9 = { .f0 = nl_member_11, .f1 = nl_member_13, };
    const nl_type_10 nl_local_2 = nl_product_9;
    (void)nl_local_2;
    const size_t nl_local_3 = ((size_t)UINTMAX_C(276));
    (void)nl_local_3;
    const size_t nl_local_4 = ((size_t)UINTMAX_C(211));
    (void)nl_local_4;
    const size_t nl_binary_24 = nl_local_3 - nl_local_4;
    const size_t nl_local_5 = nl_binary_24;
    (void)nl_local_5;
    const size_t nl_local_6 = ((size_t)UINTMAX_C(64));
    (void)nl_local_6;
    const size_t nl_actual_30_0 = nl_local_5;
    const size_t nl_actual_30_1 = nl_local_6;
    const _Bool nl_call_30 = nl_fn_10(nl_actual_30_0, nl_actual_30_1);
    const _Bool nl_local_10 = nl_call_30;
    (void)nl_local_10;
    const _Bool nl_local_11 = nl_local_10;
    (void)nl_local_11;
    uint8_t nl_if_value_1_39;
    if (nl_local_11) {
        const uint8_t nl_local_12 = nl_local_1.f0;
        (void)nl_local_12;
        const uint8_t nl_local_13 = nl_local_1.f1;
        (void)nl_local_13;
        (void)nl_local_12;
        (void)nl_local_13;
        ++seen_exits;
        return;
    } else {
        const uint8_t nl_local_12 = nl_local_2.f0;
        (void)nl_local_12;
        (void)nl_local_12;
        uint8_t nl_loan_result_7;
        {
            uint8_t *const nl_local_13 = &nl_local_1.f0;
            const uint8_t nl_incoming_9 = 132;
            const uint8_t nl_replace_old_9 = *nl_local_13;
            ++seen_changes;
            *nl_local_13 = nl_incoming_9;
            nl_loan_result_7 = nl_replace_old_9;
        }
        nl_if_value_1_39 = nl_loan_result_7;
    }
    const uint8_t nl_local_14 = nl_if_value_1_39;
    (void)nl_local_14;
    const uint8_t nl_local_15 = nl_local_1.f0;
    (void)nl_local_15;
    const uint8_t nl_local_16 = nl_local_1.f1;
    (void)nl_local_16;
    (void)nl_local_14;
    (void)nl_local_15;
    (void)nl_local_16;
    if (nl_local_14 != 57) abort();
    if (nl_local_15 != 132) abort();
    if (nl_local_16 != 218) abort();
    if (nl_local_2.f0 != 57) abort();
    if (nl_local_2.f1 != 218) abort();
    return;
}

int main(void)
{
    nl_fn_11();
    if (seen_changes != 1 || seen_exits != 0) abort();
    return 0;
}
