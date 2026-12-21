#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(sizeof(_Bool) == 1 && _Alignof(_Bool) == 1, "NewLang bool target layout");
typedef struct { _Bool f0; uint8_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 1, "NewLang nominal field layout");
static nl_type_10 nl_fn_10(const nl_type_10 *const nl_local_3, const uint8_t nl_local_4);
static void nl_fn_11(void);

static nl_type_10 nl_fn_10(const nl_type_10 *const nl_local_3, const uint8_t nl_local_4)
{
    (void)nl_local_3;
    (void)nl_local_4;
    const _Bool *const nl_field_ref_4 = &(nl_local_3->f0);
    const _Bool nl_read_5 = *nl_field_ref_4;
    const _Bool nl_member_6 = nl_read_5;
    const uint8_t nl_member_8 = nl_local_4;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_6, .f1 = nl_member_8, };
    return nl_product_2;
}

static void nl_fn_11(void)
{
    const _Bool nl_member_4 = ((_Bool)1);
    const uint8_t nl_member_6 = 17;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    const nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    nl_type_10 nl_loan_result_9;
    {
        const nl_type_10 *const nl_local_2 = &nl_local_1;
        (void)nl_local_2;
        const nl_type_10 *const nl_actual_11_0 = nl_local_2;
        const uint8_t nl_actual_11_1 = 29;
        const nl_type_10 nl_call_11 = nl_fn_10(nl_actual_11_0, nl_actual_11_1);
        nl_loan_result_9 = nl_call_11;
    }
    const nl_type_10 nl_local_5 = nl_loan_result_9;
    (void)nl_local_5;
    if (!(nl_local_5.f0)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_21_0 = nl_local_5.f1;
    const uint8_t nl_int_21_1 = 29;
    const _Bool nl_binary_21 = (_Bool)((uintmax_t)nl_int_21_0 == (uintmax_t)nl_int_21_1);
    if (!(nl_binary_21)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_26_0 = nl_local_1.f1;
    const uint8_t nl_int_26_1 = 17;
    const _Bool nl_binary_26 = (_Bool)((uintmax_t)nl_int_26_0 == (uintmax_t)nl_int_26_1);
    if (!(nl_binary_26)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
