#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
typedef struct { uint8_t f0; uint8_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 1, "NewLang nominal field layout");
static nl_type_10 nl_fn_11(uint8_t *const nl_local_5, const nl_type_10 nl_local_6);
static void nl_fn_10(void);

static nl_type_10 nl_fn_11(uint8_t *const nl_local_5, const nl_type_10 nl_local_6)
{
    (void)nl_local_5;
    (void)nl_local_6;
    const uint8_t nl_incoming_2 = nl_local_6.f0;
    const uint8_t nl_replace_old_2 = *nl_local_5;
    *nl_local_5 = nl_incoming_2;
    const uint8_t nl_local_7 = nl_replace_old_2;
    (void)nl_local_7;
    const uint8_t nl_member_9 = nl_local_7;
    const uint8_t nl_member_11 = nl_local_6.f1;
    const nl_type_10 nl_product_7 = { .f0 = nl_member_9, .f1 = nl_member_11, };
    return nl_product_7;
}

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 23;
    const uint8_t nl_member_6 = 27;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    const nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const uint8_t nl_member_11 = 33;
    const uint8_t nl_member_13 = 37;
    const nl_type_10 nl_product_9 = { .f0 = nl_member_11, .f1 = nl_member_13, };
    const nl_type_10 nl_local_2 = nl_product_9;
    (void)nl_local_2;
    uint8_t nl_local_3 = 23;
    (void)nl_local_3;
    nl_type_10 nl_loan_result_19;
    {
        uint8_t *const nl_local_4 = &nl_local_3;
        (void)nl_local_4;
        uint8_t *const nl_actual_21_0 = nl_local_4;
        const nl_type_10 nl_actual_21_1 = nl_local_2;
        const nl_type_10 nl_call_21 = nl_fn_11(nl_actual_21_0, nl_actual_21_1);
        nl_loan_result_19 = nl_call_21;
    }
    const nl_type_10 nl_local_8 = nl_loan_result_19;
    (void)nl_local_8;
    const uint8_t nl_int_28_0 = nl_local_8.f0;
    const uint8_t nl_int_28_1 = 23;
    const _Bool nl_binary_28 = (_Bool)((uintmax_t)nl_int_28_0 == (uintmax_t)nl_int_28_1);
    if (!(nl_binary_28)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_33_0 = nl_local_8.f1;
    const uint8_t nl_int_33_1 = 37;
    const _Bool nl_binary_33 = (_Bool)((uintmax_t)nl_int_33_0 == (uintmax_t)nl_int_33_1);
    if (!(nl_binary_33)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_38_0 = nl_local_3;
    const uint8_t nl_int_38_1 = 33;
    const _Bool nl_binary_38 = (_Bool)((uintmax_t)nl_int_38_0 == (uintmax_t)nl_int_38_1);
    if (!(nl_binary_38)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_43_0 = nl_local_1.f0;
    const uint8_t nl_int_43_1 = 23;
    const _Bool nl_binary_43 = (_Bool)((uintmax_t)nl_int_43_0 == (uintmax_t)nl_int_43_1);
    if (!(nl_binary_43)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_48_0 = nl_local_1.f1;
    const uint8_t nl_int_48_1 = 27;
    const _Bool nl_binary_48 = (_Bool)((uintmax_t)nl_int_48_0 == (uintmax_t)nl_int_48_1);
    if (!(nl_binary_48)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
