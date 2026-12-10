#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { uint8_t f0; uint8_t f1; uint8_t f2; uint8_t f3; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 4 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 1, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f2) == 2, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f3) == 3, "NewLang nominal field layout");
typedef struct { uint8_t f0; uint8_t f1; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 2 && _Alignof(nl_type_11) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 1, "NewLang nominal field layout");
typedef struct { nl_type_11 f0; nl_type_10 f1; nl_type_10 f2; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 10 && _Alignof(nl_type_12) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 2, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f2) == 6, "NewLang nominal field layout");
typedef struct { nl_type_12 f0; nl_type_10 f1; } nl_type_13;
_Static_assert(sizeof(nl_type_13) == 14 && _Alignof(nl_type_13) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_13, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_13, f1) == 10, "NewLang nominal field layout");
static nl_type_12 nl_fn_10(nl_type_10 nl_local_5, const _Bool nl_local_6);
static nl_type_13 nl_fn_12(const _Bool nl_local_3);
static void nl_fn_11(void);

static nl_type_12 nl_fn_10(nl_type_10 nl_local_5, const _Bool nl_local_6)
{
    (void)nl_local_5;
    (void)nl_local_6;
    const nl_type_10 nl_local_7 = nl_local_5;
    (void)nl_local_7;
    nl_type_11 nl_if_value_1_6;
    if (nl_local_6) {
        uint8_t nl_loan_result_2;
        {
            uint8_t *const nl_local_8 = &nl_local_5.f0;
            const uint8_t nl_incoming_4 = 32;
            const uint8_t nl_replace_old_4 = *nl_local_8;
            *nl_local_8 = nl_incoming_4;
            nl_loan_result_2 = nl_replace_old_4;
        }
        const uint8_t nl_local_9 = nl_loan_result_2;
        (void)nl_local_9;
        uint8_t nl_loan_result_9;
        {
            uint8_t *const nl_local_10 = &nl_local_5.f1;
            const uint8_t nl_incoming_11 = 79;
            const uint8_t nl_replace_old_11 = *nl_local_10;
            *nl_local_10 = nl_incoming_11;
            nl_loan_result_9 = nl_replace_old_11;
        }
        const uint8_t nl_local_11 = nl_loan_result_9;
        (void)nl_local_11;
        (void)nl_local_9;
        (void)nl_local_11;
        const uint8_t nl_member_22 = nl_local_9;
        const uint8_t nl_member_24 = nl_local_11;
        const nl_type_11 nl_product_20 = { .f0 = nl_member_22, .f1 = nl_member_24, };
        nl_if_value_1_6 = nl_product_20;
    } else {
        uint8_t nl_loan_result_2;
        {
            uint8_t *const nl_local_8 = &nl_local_5.f0;
            const uint8_t nl_incoming_4 = 47;
            const uint8_t nl_replace_old_4 = *nl_local_8;
            *nl_local_8 = nl_incoming_4;
            nl_loan_result_2 = nl_replace_old_4;
        }
        const uint8_t nl_local_9 = nl_loan_result_2;
        (void)nl_local_9;
        uint8_t nl_loan_result_9;
        {
            uint8_t *const nl_local_10 = &nl_local_5.f1;
            const uint8_t nl_incoming_11 = 86;
            const uint8_t nl_replace_old_11 = *nl_local_10;
            *nl_local_10 = nl_incoming_11;
            nl_loan_result_9 = nl_replace_old_11;
        }
        const uint8_t nl_local_11 = nl_loan_result_9;
        (void)nl_local_11;
        (void)nl_local_9;
        (void)nl_local_11;
        const uint8_t nl_member_22 = nl_local_9;
        const uint8_t nl_member_24 = nl_local_11;
        const nl_type_11 nl_product_20 = { .f0 = nl_member_22, .f1 = nl_member_24, };
        nl_if_value_1_6 = nl_product_20;
    }
    const nl_type_11 nl_pattern_7 = nl_if_value_1_6;
    const uint8_t nl_local_8 = nl_pattern_7.f0;
    (void)nl_local_8;
    const uint8_t nl_local_9 = nl_pattern_7.f1;
    (void)nl_local_9;
    const uint8_t nl_member_13 = nl_local_8;
    const uint8_t nl_member_15 = nl_local_9;
    const nl_type_11 nl_product_11 = { .f0 = nl_member_13, .f1 = nl_member_15, };
    const nl_type_11 nl_member_16 = nl_product_11;
    const nl_type_10 nl_member_18 = nl_local_5;
    const nl_type_10 nl_member_20 = nl_local_7;
    const nl_type_12 nl_product_10 = { .f0 = nl_member_16, .f1 = nl_member_18, .f2 = nl_member_20, };
    return nl_product_10;
}

static nl_type_13 nl_fn_12(const _Bool nl_local_3)
{
    (void)nl_local_3;
    const uint8_t nl_member_4 = 32;
    const uint8_t nl_member_6 = 25;
    const uint8_t nl_member_8 = 18;
    const uint8_t nl_member_10 = 11;
    const nl_type_10 nl_product_2 = { .f3 = nl_member_4, .f2 = nl_member_6, .f1 = nl_member_8, .f0 = nl_member_10, };
    const nl_type_10 nl_local_4 = nl_product_2;
    (void)nl_local_4;
    const nl_type_10 nl_actual_13_0 = nl_local_4;
    const _Bool nl_actual_13_1 = nl_local_3;
    const nl_type_12 nl_call_13 = nl_fn_10(nl_actual_13_0, nl_actual_13_1);
    const nl_type_12 nl_local_10 = nl_call_13;
    (void)nl_local_10;
    const nl_type_10 nl_member_20 = nl_local_4;
    const nl_type_12 nl_member_22 = nl_local_10;
    const nl_type_13 nl_product_18 = { .f1 = nl_member_20, .f0 = nl_member_22, };
    return nl_product_18;
}

static void nl_fn_11(void)
{
    const _Bool nl_binary_4 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(9));
    const _Bool nl_local_1 = nl_binary_4;
    (void)nl_local_1;
    const _Bool nl_binary_9 = ((size_t)UINTMAX_C(9)) < ((size_t)UINTMAX_C(2));
    const _Bool nl_local_2 = nl_binary_9;
    (void)nl_local_2;
    const _Bool nl_actual_12_0 = nl_local_1;
    const nl_type_13 nl_call_12 = nl_fn_12(nl_actual_12_0);
    (void)nl_call_12;
    const _Bool nl_actual_15_0 = nl_local_2;
    const nl_type_13 nl_call_15 = nl_fn_12(nl_actual_15_0);
    (void)nl_call_15;
    const _Bool nl_actual_18_0 = nl_local_1;
    const nl_type_13 nl_call_18 = nl_fn_12(nl_actual_18_0);
    (void)nl_call_18;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
