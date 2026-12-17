#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { uint8_t f0; uint8_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 1, "NewLang nominal field layout");
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    const size_t nl_local_1 = ((size_t)UINTMAX_C(4));
    (void)nl_local_1;
    const uint8_t nl_member_7 = 5;
    const uint8_t nl_member_9 = 12;
    const nl_type_10 nl_product_5 = { .f0 = nl_member_7, .f1 = nl_member_9, };
    nl_type_10 nl_local_2 = nl_product_5;
    (void)nl_local_2;
    size_t nl_loan_result_12;
    {
        const size_t *const nl_local_3 = &nl_local_1;
        (void)nl_local_3;
        const size_t nl_read_15 = *nl_local_3;
        nl_loan_result_12 = nl_read_15;
    }
    const size_t nl_local_4 = nl_loan_result_12;
    (void)nl_local_4;
    uint8_t nl_loan_result_18;
    {
        uint8_t *const nl_local_5 = &nl_local_2.f0;
        (void)nl_local_5;
        const uint8_t nl_incoming_20 = 7;
        const uint8_t nl_replace_old_20 = *nl_local_5;
        *nl_local_5 = nl_incoming_20;
        nl_loan_result_18 = nl_replace_old_20;
    }
    const uint8_t nl_local_6 = nl_loan_result_18;
    (void)nl_local_6;
    const uint8_t nl_local_7 = nl_local_2.f0;
    (void)nl_local_7;
    const uint8_t nl_local_8 = nl_local_2.f1;
    (void)nl_local_8;
    const _Bool nl_binary_33 = nl_local_4 == ((size_t)UINTMAX_C(4));
    if (!(nl_binary_33)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_38_0 = nl_local_6;
    const uint8_t nl_int_38_1 = 5;
    const _Bool nl_binary_38 = (_Bool)((uintmax_t)nl_int_38_0 == (uintmax_t)nl_int_38_1);
    if (!(nl_binary_38)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_43_0 = nl_local_7;
    const uint8_t nl_int_43_1 = 7;
    const _Bool nl_binary_43 = (_Bool)((uintmax_t)nl_int_43_0 == (uintmax_t)nl_int_43_1);
    if (!(nl_binary_43)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_48_0 = nl_local_8;
    const uint8_t nl_int_48_1 = 12;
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
