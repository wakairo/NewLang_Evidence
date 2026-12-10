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
static void nl_fn_11(uint8_t *const nl_local_6, const uint8_t nl_local_7);
static void nl_fn_10(void);

static void nl_fn_11(uint8_t *const nl_local_6, const uint8_t nl_local_7)
{
    (void)nl_local_6;
    (void)nl_local_7;
    const size_t nl_local_8 = ((size_t)UINTMAX_C(12));
    (void)nl_local_8;
    const size_t nl_local_9 = ((size_t)UINTMAX_C(9));
    (void)nl_local_9;
    const _Bool nl_binary_10 = nl_local_8 < nl_local_9;
    if (nl_binary_10) {
        ++seen_exits;
        return;
    } else {
        const uint8_t nl_incoming_2 = nl_local_7;
        const uint8_t nl_replace_old_2 = *nl_local_6;
        ++seen_changes;
        *nl_local_6 = nl_incoming_2;
        const uint8_t nl_local_10 = nl_replace_old_2;
        (void)nl_local_10;
        (void)nl_local_10;
    }
    return;
}

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 53;
    const uint8_t nl_member_6 = 174;
    const nl_type_10 nl_product_2 = { .f1 = nl_member_4, .f0 = nl_member_6, };
    nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const uint8_t nl_member_11 = 26;
    const uint8_t nl_member_13 = 91;
    const nl_type_10 nl_product_9 = { .f0 = nl_member_11, .f1 = nl_member_13, };
    nl_type_10 nl_local_2 = nl_product_9;
    (void)nl_local_2;
    const uint8_t nl_local_3 = nl_local_1.f1;
    (void)nl_local_3;
    const uint8_t nl_local_4 = nl_local_1.f0;
    (void)nl_local_4;
    {
        uint8_t *const nl_local_5 = &nl_local_1.f1;
        uint8_t *const nl_actual_24_0 = nl_local_5;
        const uint8_t nl_actual_24_1 = 106;
        nl_fn_11(nl_actual_24_0, nl_actual_24_1);
        uint8_t *const nl_actual_28_0 = nl_local_5;
        const uint8_t nl_actual_28_1 = 106;
        nl_fn_11(nl_actual_28_0, nl_actual_28_1);
    }
    const uint8_t nl_local_16 = nl_local_1.f1;
    (void)nl_local_16;
    const uint8_t nl_local_17 = nl_local_1.f0;
    (void)nl_local_17;
    uint8_t nl_loan_result_39;
    {
        uint8_t *const nl_local_18 = &nl_local_2.f0;
        const uint8_t nl_incoming_41 = nl_local_16;
        const uint8_t nl_replace_old_41 = *nl_local_18;
        ++seen_changes;
        *nl_local_18 = nl_incoming_41;
        nl_loan_result_39 = nl_replace_old_41;
    }
    const uint8_t nl_local_19 = nl_loan_result_39;
    (void)nl_local_19;
    const uint8_t nl_local_20 = nl_local_2.f0;
    (void)nl_local_20;
    (void)nl_local_3;
    (void)nl_local_4;
    (void)nl_local_16;
    (void)nl_local_17;
    (void)nl_local_19;
    (void)nl_local_20;
    if (nl_local_3 != 53) abort();
    if (nl_local_4 != 174) abort();
    if (nl_local_16 != 106) abort();
    if (nl_local_17 != 174) abort();
    if (nl_local_19 != 26) abort();
    if (nl_local_20 != 106) abort();
    return;
}

int main(void)
{
    nl_fn_10();
    if (seen_changes != 3 || seen_exits != 0) abort();
    return 0;
}
