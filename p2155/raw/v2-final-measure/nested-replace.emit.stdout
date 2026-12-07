#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { size_t f0; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 8 && _Alignof(nl_type_10) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
typedef struct { nl_type_10 f0; uint8_t f1; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 16 && _Alignof(nl_type_11) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 8, "NewLang nominal field layout");
static nl_type_11 nl_fn_10(nl_type_11 nl_local_2, const nl_type_10 nl_local_3);
static void nl_fn_11(void);

static nl_type_11 nl_fn_10(nl_type_11 nl_local_2, const nl_type_10 nl_local_3)
{
    (void)nl_local_2;
    (void)nl_local_3;
    nl_type_10 nl_loan_result_2;
    {
        nl_type_10 *const nl_local_4 = &nl_local_2.f0;
        const nl_type_10 nl_incoming_4 = nl_local_3;
        const nl_type_10 nl_replace_old_4 = *nl_local_4;
        *nl_local_4 = nl_incoming_4;
        nl_loan_result_2 = nl_replace_old_4;
    }
    const nl_type_10 nl_local_5 = nl_loan_result_2;
    (void)nl_local_5;
    const size_t nl_local_6 = nl_local_5.f0;
    (void)nl_local_6;
    const nl_type_10 nl_local_7 = nl_local_2.f0;
    (void)nl_local_7;
    const size_t nl_local_8 = nl_local_7.f0;
    (void)nl_local_8;
    const nl_type_10 nl_member_20 = nl_local_2.f0;
    const uint8_t nl_member_22 = nl_local_2.f1;
    const nl_type_11 nl_product_18 = { .f0 = nl_member_20, .f1 = nl_member_22, };
    return nl_product_18;
}

static void nl_fn_11(void)
{
    const size_t nl_member_5 = ((size_t)UINTMAX_C(4019));
    const nl_type_10 nl_product_3 = { .f0 = nl_member_5, };
    const nl_type_10 nl_member_6 = nl_product_3;
    const uint8_t nl_member_8 = 23;
    const nl_type_11 nl_product_2 = { .f0 = nl_member_6, .f1 = nl_member_8, };
    const nl_type_11 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const nl_type_11 nl_actual_11_0 = nl_local_1;
    const size_t nl_member_15 = ((size_t)UINTMAX_C(7311));
    const nl_type_10 nl_product_13 = { .f0 = nl_member_15, };
    const nl_type_10 nl_actual_11_1 = nl_product_13;
    const nl_type_11 nl_call_11 = nl_fn_10(nl_actual_11_0, nl_actual_11_1);
    const nl_type_11 nl_local_9 = nl_call_11;
    (void)nl_local_9;
    const nl_type_11 nl_pattern_19 = nl_local_9;
    const nl_type_10 nl_local_10 = nl_pattern_19.f0;
    (void)nl_local_10;
    const uint8_t nl_local_11 = nl_pattern_19.f1;
    (void)nl_local_11;
    const size_t nl_local_12 = nl_local_10.f0;
    (void)nl_local_12;
    const nl_type_10 nl_local_13 = nl_local_1.f0;
    (void)nl_local_13;
    const size_t nl_local_14 = nl_local_13.f0;
    (void)nl_local_14;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
