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
typedef struct { uint8_t f0; size_t f1; uint8_t f2; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 24 && _Alignof(nl_type_10) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f2) == 16, "NewLang nominal field layout");
static uint8_t nl_fn_10(uint8_t *const nl_local_7, const _Bool nl_local_8);
static void nl_fn_11(void);

static uint8_t nl_fn_10(uint8_t *const nl_local_7, const _Bool nl_local_8)
{
    (void)nl_local_7;
    (void)nl_local_8;
    if (nl_local_8) {
        const uint8_t nl_incoming_2 = 79;
        const uint8_t nl_replace_old_2 = *nl_local_7;
        *nl_local_7 = nl_incoming_2;
        const uint8_t nl_local_9 = nl_replace_old_2;
        (void)nl_local_9;
        return nl_local_9;
    } else {
        const uint8_t nl_read_3 = *nl_local_7;
        const uint8_t nl_local_9 = nl_read_3;
        (void)nl_local_9;
        const uint8_t nl_local_10 = nl_local_9;
        (void)nl_local_10;
        return nl_local_10;
    }
}

static void nl_fn_11(void)
{
    const uint8_t nl_member_4 = 12;
    const size_t nl_member_6 = ((size_t)UINTMAX_C(95));
    const uint8_t nl_member_8 = 7;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, .f2 = nl_member_8, };
    nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(1));
    (void)nl_local_2;
    const size_t nl_local_3 = ((size_t)UINTMAX_C(4));
    (void)nl_local_3;
    const _Bool nl_binary_19 = nl_local_2 < nl_local_3;
    const _Bool nl_local_4 = nl_binary_19;
    (void)nl_local_4;
    const _Bool nl_binary_24 = nl_local_3 < nl_local_2;
    const _Bool nl_local_5 = nl_binary_24;
    (void)nl_local_5;
    uint8_t nl_loan_result_27;
    {
        uint8_t *const nl_local_6 = &nl_local_1.f0;
        (void)nl_local_6;
        uint8_t *const nl_actual_29_0 = nl_local_6;
        const _Bool nl_actual_29_1 = nl_local_4;
        const uint8_t nl_call_29 = nl_fn_10(nl_actual_29_0, nl_actual_29_1);
        nl_loan_result_27 = nl_call_29;
    }
    const uint8_t nl_local_9 = nl_loan_result_27;
    (void)nl_local_9;
    const uint8_t nl_local_10 = nl_local_1.f0;
    (void)nl_local_10;
    const size_t nl_local_11 = nl_local_1.f1;
    (void)nl_local_11;
    uint8_t nl_loan_result_40;
    {
        uint8_t *const nl_local_12 = &nl_local_1.f0;
        (void)nl_local_12;
        uint8_t *const nl_actual_42_0 = nl_local_12;
        const _Bool nl_actual_42_1 = nl_local_5;
        const uint8_t nl_call_42 = nl_fn_10(nl_actual_42_0, nl_actual_42_1);
        nl_loan_result_40 = nl_call_42;
    }
    const uint8_t nl_local_15 = nl_loan_result_40;
    (void)nl_local_15;
    const uint8_t nl_local_16 = nl_local_1.f0;
    (void)nl_local_16;
    const size_t nl_local_17 = nl_local_1.f1;
    (void)nl_local_17;
    const uint8_t nl_int_55_0 = nl_local_9;
    const uint8_t nl_int_55_1 = 12;
    const _Bool nl_binary_55 = (_Bool)((uintmax_t)nl_int_55_0 == (uintmax_t)nl_int_55_1);
    if (!(nl_binary_55)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_60_0 = nl_local_10;
    const uint8_t nl_int_60_1 = 79;
    const _Bool nl_binary_60 = (_Bool)((uintmax_t)nl_int_60_0 == (uintmax_t)nl_int_60_1);
    if (!(nl_binary_60)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_65 = nl_local_11 == ((size_t)UINTMAX_C(95));
    if (!(nl_binary_65)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_70_0 = nl_local_15;
    const uint8_t nl_int_70_1 = 79;
    const _Bool nl_binary_70 = (_Bool)((uintmax_t)nl_int_70_0 == (uintmax_t)nl_int_70_1);
    if (!(nl_binary_70)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_75_0 = nl_local_16;
    const uint8_t nl_int_75_1 = 79;
    const _Bool nl_binary_75 = (_Bool)((uintmax_t)nl_int_75_0 == (uintmax_t)nl_int_75_1);
    if (!(nl_binary_75)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_80 = nl_local_17 == ((size_t)UINTMAX_C(95));
    if (!(nl_binary_80)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_85_0 = nl_local_1.f2;
    const uint8_t nl_int_85_1 = 7;
    const _Bool nl_binary_85 = (_Bool)((uintmax_t)nl_int_85_0 == (uintmax_t)nl_int_85_1);
    if (!(nl_binary_85)) {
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
