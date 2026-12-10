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
typedef struct { uint8_t f0; size_t f1; _Bool f2; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 24 && _Alignof(nl_type_10) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f2) == 16, "NewLang nominal field layout");
typedef struct { nl_type_10 f0; uint8_t f1; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 32 && _Alignof(nl_type_11) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 24, "NewLang nominal field layout");
typedef struct { nl_type_10 f0; nl_type_11 f1; nl_type_11 f2; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 88 && _Alignof(nl_type_12) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 24, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f2) == 56, "NewLang nominal field layout");
static nl_type_12 nl_fn_11(const _Bool nl_local_3);
static void nl_fn_10(void);

static nl_type_12 nl_fn_11(const _Bool nl_local_3)
{
    (void)nl_local_3;
    const uint8_t nl_member_5 = 17;
    const size_t nl_member_7 = ((size_t)UINTMAX_C(123));
    const _Bool nl_binary_10 = ((size_t)UINTMAX_C(1)) < ((size_t)UINTMAX_C(2));
    const _Bool nl_member_11 = nl_binary_10;
    const nl_type_10 nl_product_3 = { .f0 = nl_member_5, .f1 = nl_member_7, .f2 = nl_member_11, };
    const nl_type_10 nl_member_12 = nl_product_3;
    const uint8_t nl_member_14 = 93;
    const nl_type_11 nl_product_2 = { .f0 = nl_member_12, .f1 = nl_member_14, };
    nl_type_11 nl_local_4 = nl_product_2;
    (void)nl_local_4;
    const nl_type_11 nl_local_5 = nl_local_4;
    (void)nl_local_5;
    nl_type_10 nl_if_value_1_21;
    if (nl_local_3) {
        nl_type_10 nl_loan_result_2;
        {
            nl_type_10 *const nl_local_6 = &nl_local_4.f0;
            const size_t nl_member_8 = ((size_t)UINTMAX_C(412));
            const _Bool nl_binary_11 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(1));
            const _Bool nl_member_12 = nl_binary_11;
            const uint8_t nl_member_14 = 29;
            const nl_type_10 nl_product_6 = { .f1 = nl_member_8, .f2 = nl_member_12, .f0 = nl_member_14, };
            const nl_type_10 nl_incoming_4 = nl_product_6;
            const nl_type_10 nl_replace_old_4 = *nl_local_6;
            *nl_local_6 = nl_incoming_4;
            nl_loan_result_2 = nl_replace_old_4;
        }
        nl_if_value_1_21 = nl_loan_result_2;
    } else {
        nl_type_10 nl_loan_result_2;
        {
            nl_type_10 *const nl_local_6 = &nl_local_4.f0;
            const _Bool nl_binary_9 = ((size_t)UINTMAX_C(1)) < ((size_t)UINTMAX_C(2));
            const _Bool nl_member_10 = nl_binary_9;
            const uint8_t nl_member_12 = 61;
            const size_t nl_member_14 = ((size_t)UINTMAX_C(735));
            const nl_type_10 nl_product_6 = { .f2 = nl_member_10, .f0 = nl_member_12, .f1 = nl_member_14, };
            const nl_type_10 nl_incoming_4 = nl_product_6;
            const nl_type_10 nl_replace_old_4 = *nl_local_6;
            *nl_local_6 = nl_incoming_4;
            nl_loan_result_2 = nl_replace_old_4;
        }
        nl_if_value_1_21 = nl_loan_result_2;
    }
    const nl_type_10 nl_local_6 = nl_if_value_1_21;
    (void)nl_local_6;
    const nl_type_11 nl_member_26 = nl_local_5;
    const nl_type_10 nl_member_28 = nl_local_6;
    const nl_type_11 nl_member_30 = nl_local_4;
    const nl_type_12 nl_product_24 = { .f2 = nl_member_26, .f0 = nl_member_28, .f1 = nl_member_30, };
    return nl_product_24;
}

static void nl_fn_10(void)
{
    const _Bool nl_binary_4 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(9));
    const _Bool nl_local_1 = nl_binary_4;
    (void)nl_local_1;
    const _Bool nl_binary_9 = ((size_t)UINTMAX_C(9)) < ((size_t)UINTMAX_C(2));
    const _Bool nl_local_2 = nl_binary_9;
    (void)nl_local_2;
    const _Bool nl_actual_12_0 = nl_local_1;
    const nl_type_12 nl_call_12 = nl_fn_11(nl_actual_12_0);
    (void)nl_call_12;
    const _Bool nl_actual_15_0 = nl_local_2;
    const nl_type_12 nl_call_15 = nl_fn_11(nl_actual_15_0);
    (void)nl_call_15;
    const _Bool nl_actual_18_0 = nl_local_1;
    const nl_type_12 nl_call_18 = nl_fn_11(nl_actual_18_0);
    (void)nl_call_18;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
