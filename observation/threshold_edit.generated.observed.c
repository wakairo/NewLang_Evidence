#include <assert.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
_Static_assert(sizeof(_Bool) == 1 && _Alignof(_Bool) == 1, "NewLang bool target layout");
typedef struct { size_t f0; size_t f1; uint8_t f2; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 24 && _Alignof(nl_type_10) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f2) == 16, "NewLang nominal field layout");
typedef struct { nl_type_10 f0; size_t f1; _Bool f2; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 40 && _Alignof(nl_type_11) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 24, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f2) == 32, "NewLang nominal field layout");
static nl_type_11 nl_fn_11(nl_type_10 nl_local_2, const size_t nl_local_3);
static void nl_fn_10(void);

static nl_type_11 nl_fn_11(nl_type_10 nl_local_2, const size_t nl_local_3)
{
    (void)nl_local_2;
    (void)nl_local_3;
    const size_t nl_local_4 = nl_local_2.f1;
    (void)nl_local_4;
    const _Bool nl_binary_7 = nl_local_3 < nl_local_4;
    const _Bool nl_local_5 = nl_binary_7;
    (void)nl_local_5;
    nl_type_11 nl_if_value_1_11;
    if (nl_local_5) {
        size_t nl_loan_result_2;
        {
            size_t *const nl_local_6 = &nl_local_2.f0;
            (void)nl_local_6;
            const size_t nl_incoming_4 = nl_local_3;
            const size_t nl_replace_old_4 = *nl_local_6;
            *nl_local_6 = nl_incoming_4;
            nl_loan_result_2 = nl_replace_old_4;
        }
        const size_t nl_local_7 = nl_loan_result_2;
        (void)nl_local_7;
        const nl_type_10 nl_member_11 = nl_local_2;
        const size_t nl_member_13 = nl_local_7;
        const _Bool nl_member_15 = nl_local_5;
        const nl_type_11 nl_product_9 = { .f0 = nl_member_11, .f1 = nl_member_13, .f2 = nl_member_15, };
        nl_if_value_1_11 = nl_product_9;
    } else {
        const size_t nl_local_6 = nl_local_2.f0;
        (void)nl_local_6;
        const nl_type_10 nl_member_7 = nl_local_2;
        const size_t nl_member_9 = nl_local_6;
        const _Bool nl_member_11 = nl_local_5;
        const nl_type_11 nl_product_5 = { .f0 = nl_member_7, .f1 = nl_member_9, .f2 = nl_member_11, };
        nl_if_value_1_11 = nl_product_5;
    }
    return nl_if_value_1_11;
}

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 7;
    const size_t nl_member_6 = ((size_t)UINTMAX_C(1024));
    const size_t nl_member_8 = ((size_t)UINTMAX_C(288));
    const nl_type_10 nl_product_2 = { .f2 = nl_member_4, .f1 = nl_member_6, .f0 = nl_member_8, };
    const nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const nl_type_10 nl_actual_11_0 = nl_local_1;
    const size_t nl_actual_11_1 = ((size_t)UINTMAX_C(513));
    const nl_type_11 nl_call_11 = nl_fn_11(nl_actual_11_0, nl_actual_11_1);
    const nl_type_11 nl_local_6 = nl_call_11;
    (void)nl_local_6;
    const nl_type_10 nl_actual_16_0 = nl_local_1;
    const size_t nl_actual_16_1 = ((size_t)UINTMAX_C(1024));
    const nl_type_11 nl_call_16 = nl_fn_11(nl_actual_16_0, nl_actual_16_1);
    const nl_type_11 nl_local_11 = nl_call_16;
    (void)nl_local_11;
    const nl_type_11 nl_pattern_22 = nl_local_6;
    const nl_type_10 nl_local_12 = nl_pattern_22.f0;
    (void)nl_local_12;
    const size_t nl_local_13 = nl_pattern_22.f1;
    (void)nl_local_13;
    const _Bool nl_local_14 = nl_pattern_22.f2;
    (void)nl_local_14;
    const size_t nl_local_15 = nl_local_12.f0;
    (void)nl_local_15;
    const nl_type_10 nl_local_16 = nl_local_11.f0;
    (void)nl_local_16;
    const size_t nl_local_17 = nl_local_16.f0;
    (void)nl_local_17;
    const size_t nl_local_18 = nl_local_1.f0;
    (void)nl_local_18;
    assert(nl_local_15 == 513 && nl_local_13 == 288 && nl_local_14);
    assert(nl_local_12.f1 == 1024 && nl_local_12.f2 == 7);
    assert(nl_local_17 == 288 && nl_local_11.f1 == 288 && !nl_local_11.f2);
    assert(nl_local_16.f1 == 1024 && nl_local_16.f2 == 7);
    assert(nl_local_18 == 288 && nl_local_1.f1 == 1024 && nl_local_1.f2 == 7);
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
