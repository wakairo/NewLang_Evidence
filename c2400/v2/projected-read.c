#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
_Static_assert(UINT16_MAX == 65535 && sizeof(uint16_t) == 2 && _Alignof(uint16_t) == 2, "NewLang requires the checked u16 target layout");
#include <stddef.h>
typedef struct { uint16_t f0; uint8_t f1; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 4 && _Alignof(nl_type_11) == 2, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 2, "NewLang nominal field layout");
typedef struct { nl_type_11 f0; uint8_t f1; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 6 && _Alignof(nl_type_12) == 2, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 4, "NewLang nominal field layout");
static nl_type_11 nl_fn_10(const nl_type_11 *const nl_local_3);
static void nl_fn_11(void);

static nl_type_11 nl_fn_10(const nl_type_11 *const nl_local_3)
{
    (void)nl_local_3;
    const nl_type_11 nl_read_3 = *nl_local_3;
    return nl_read_3;
}

static void nl_fn_11(void)
{
    const uint16_t nl_member_5 = ((uint16_t)UINT16_C(513));
    const uint8_t nl_member_7 = 17;
    const nl_type_11 nl_product_3 = { .f0 = nl_member_5, .f1 = nl_member_7, };
    const nl_type_11 nl_member_8 = nl_product_3;
    const uint8_t nl_member_10 = 71;
    const nl_type_12 nl_product_2 = { .f0 = nl_member_8, .f1 = nl_member_10, };
    const nl_type_12 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    nl_type_11 nl_loan_result_13;
    {
        const nl_type_12 *const nl_local_2 = &nl_local_1;
        (void)nl_local_2;
        const nl_type_11 *const nl_field_ref_17 = &(nl_local_2->f0);
        const nl_type_11 *const nl_actual_15_0 = nl_field_ref_17;
        const nl_type_11 nl_call_15 = nl_fn_10(nl_actual_15_0);
        nl_loan_result_13 = nl_call_15;
    }
    const nl_type_11 nl_local_4 = nl_loan_result_13;
    (void)nl_local_4;
    const uint16_t nl_int_22_0 = nl_local_4.f0;
    const uint16_t nl_int_22_1 = ((uint16_t)UINT16_C(513));
    const _Bool nl_binary_22 = (_Bool)((uintmax_t)nl_int_22_0 == (uintmax_t)nl_int_22_1);
    if (!(nl_binary_22)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_27_0 = nl_local_4.f1;
    const uint8_t nl_int_27_1 = 17;
    const _Bool nl_binary_27 = (_Bool)((uintmax_t)nl_int_27_0 == (uintmax_t)nl_int_27_1);
    if (!(nl_binary_27)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_32_0 = nl_local_1.f1;
    const uint8_t nl_int_32_1 = 71;
    const _Bool nl_binary_32 = (_Bool)((uintmax_t)nl_int_32_0 == (uintmax_t)nl_int_32_1);
    if (!(nl_binary_32)) {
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
