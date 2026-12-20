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
typedef struct { void *address; } nl_grant_box;
typedef struct { nl_grant_box *f0, *f1; } nl_type_11;
typedef struct { uint8_t f0; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
static uint8_t nl_fn_11(const uint8_t nl_local_1);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const uint8_t nl_local_1)
{
    (void)nl_local_1;
    uint8_t nl_match_value_1_3;
    _Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
    nl_grant_box nl_grant_3 = {malloc(sizeof(nl_type_10))};
    if (!nl_grant_3.address) {
        nl_match_value_1_3 = 0;
    } else {
        const nl_type_11 nl_local_2 = {&nl_grant_3, &nl_grant_3};
        (void)nl_local_2;
        const nl_type_11 nl_pattern_4 = nl_local_2;
        nl_grant_box *const nl_local_3 = nl_pattern_4.f0;
        (void)nl_local_3;
        nl_grant_box *const nl_local_4 = nl_pattern_4.f1;
        (void)nl_local_4;
        nl_grant_box *const nl_local_5 = nl_local_4;
        (void)nl_local_5;
        const uint8_t nl_local_6 = 0;
        (void)nl_local_6;
        nl_grant_box * nl_loan_result_14;
        {
            const uint8_t nl_member_20 = nl_local_1;
            const nl_type_10 nl_product_18 = { .f0 = nl_member_20, };
            *(nl_type_10 *)nl_local_5->address = nl_product_18;
            nl_loan_result_14 = nl_local_5;
        }
        nl_grant_box *const nl_local_8 = nl_loan_result_14;
        (void)nl_local_8;
        nl_type_10 nl_loan_result_24;
        {
            const nl_type_10 *const nl_grant_ref_28 = (const nl_type_10 *)nl_local_8->address;
            const nl_type_10 *const nl_local_10 = nl_grant_ref_28;
            (void)nl_local_10;
            const nl_type_10 nl_read_32 = *nl_local_10;
            nl_loan_result_24 = nl_read_32;
        }
        const nl_type_10 nl_local_11 = nl_loan_result_24;
        (void)nl_local_11;
        nl_grant_box * nl_loan_result_35;
        {
            nl_loan_result_35 = nl_local_8;
        }
        nl_grant_box *const nl_local_13 = nl_loan_result_35;
        (void)nl_local_13;
        nl_grant_box *const nl_local_14 = nl_local_13;
        (void)nl_local_14;
        free(nl_local_3->address);
        nl_local_3->address = NULL;
        const size_t nl_local_15 = (size_t)nl_local_11.f0;
        (void)nl_local_15;
        const _Bool nl_binary_59 = nl_local_15 < ((size_t)UINTMAX_C(255));
        uint8_t nl_if_value_2_60;
        if (nl_binary_59) {
            const size_t nl_binary_4 = nl_local_15 + ((size_t)UINTMAX_C(1));
            nl_if_value_2_60 = (uint8_t)nl_binary_4;
        } else {
            nl_if_value_2_60 = 0;
        }
        nl_match_value_1_3 = nl_if_value_2_60;
    }
    return nl_match_value_1_3;
}

static void nl_fn_10(void)
{
    const uint8_t nl_actual_2_0 = 41;
    const uint8_t nl_call_2 = nl_fn_11(nl_actual_2_0);
    const uint8_t nl_local_2 = nl_call_2;
    (void)nl_local_2;
    const uint8_t nl_actual_6_0 = 255;
    const uint8_t nl_call_6 = nl_fn_11(nl_actual_6_0);
    const uint8_t nl_local_4 = nl_call_6;
    (void)nl_local_4;
    const uint8_t nl_int_12_0 = nl_local_2;
    const uint8_t nl_int_12_1 = 42;
    const _Bool nl_binary_12 = (_Bool)((uintmax_t)nl_int_12_0 == (uintmax_t)nl_int_12_1);
    if (!(nl_binary_12)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_17_0 = nl_local_4;
    const uint8_t nl_int_17_1 = 0;
    const _Bool nl_binary_17 = (_Bool)((uintmax_t)nl_int_17_0 == (uintmax_t)nl_int_17_1);
    if (!(nl_binary_17)) {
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
