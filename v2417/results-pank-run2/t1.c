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
typedef struct { size_t f0; size_t f1; size_t f2; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 24 && _Alignof(nl_type_11) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f2) == 16, "NewLang nominal field layout");
static int32_t nl_fn_12(nl_type_11 *const nl_local_7, const size_t nl_local_8);
static void nl_fn_10(const size_t nl_local_1, const int32_t nl_local_2, const size_t nl_local_3, const size_t nl_local_4);
static void nl_fn_11(void);

static int32_t nl_fn_12(nl_type_11 *const nl_local_7, const size_t nl_local_8)
{
    (void)nl_local_7;
    (void)nl_local_8;
    const _Bool nl_binary_4 = nl_local_8 < ((size_t)UINTMAX_C(2048));
    int32_t nl_if_value_1_5;
    if (nl_binary_4) {
        nl_if_value_1_5 = ((int32_t)UINTMAX_C(22));
    } else {
        const size_t nl_int_4_0 = nl_local_8;
        const size_t nl_int_4_1 = ((size_t)UINTMAX_C(2048));
        const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 - (uintmax_t)nl_int_4_1);
        const size_t nl_local_9 = nl_binary_4;
        (void)nl_local_9;
        const _Bool nl_binary_9 = nl_local_9 > ((size_t)UINTMAX_C(4611686018427387903));
        int32_t nl_if_value_2_10;
        if (nl_binary_9) {
            nl_if_value_2_10 = ((int32_t)UINTMAX_C(22));
        } else {
            size_t *const nl_field_ref_4 = &(nl_local_7->f2);
            const size_t nl_incoming_2 = ((size_t)UINTMAX_C(0));
            const size_t nl_replace_old_2 = *nl_field_ref_4;
            *nl_field_ref_4 = nl_incoming_2;
            const size_t nl_local_10 = nl_replace_old_2;
            (void)nl_local_10;
            size_t *const nl_field_ref_10 = &(nl_local_7->f0);
            const size_t nl_incoming_8 = nl_local_8;
            const size_t nl_replace_old_8 = *nl_field_ref_10;
            *nl_field_ref_10 = nl_incoming_8;
            const size_t nl_local_11 = nl_replace_old_8;
            (void)nl_local_11;
            nl_if_value_2_10 = ((int32_t)UINTMAX_C(0));
        }
        nl_if_value_1_5 = nl_if_value_2_10;
    }
    return nl_if_value_1_5;
}

static void nl_fn_10(const size_t nl_local_1, const int32_t nl_local_2, const size_t nl_local_3, const size_t nl_local_4)
{
    (void)nl_local_1;
    (void)nl_local_2;
    (void)nl_local_3;
    (void)nl_local_4;
    const size_t nl_member_4 = ((size_t)UINTMAX_C(131072));
    const size_t nl_member_6 = ((size_t)UINTMAX_C(8192));
    const size_t nl_member_8 = ((size_t)UINTMAX_C(7));
    const nl_type_11 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, .f2 = nl_member_8, };
    nl_type_11 nl_local_5 = nl_product_2;
    (void)nl_local_5;
    int32_t nl_loan_result_11;
    {
        nl_type_11 *const nl_local_6 = &nl_local_5;
        (void)nl_local_6;
        nl_type_11 *const nl_actual_13_0 = nl_local_6;
        const size_t nl_actual_13_1 = nl_local_1;
        const int32_t nl_call_13 = nl_fn_12(nl_actual_13_0, nl_actual_13_1);
        nl_loan_result_11 = nl_call_13;
    }
    const int32_t nl_local_9 = nl_loan_result_11;
    (void)nl_local_9;
    const int32_t nl_int_20_0 = nl_local_9;
    const int32_t nl_int_20_1 = nl_local_2;
    const _Bool nl_binary_20 = (_Bool)((intmax_t)nl_int_20_0 == (intmax_t)nl_int_20_1);
    if (!(nl_binary_20)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const size_t nl_int_25_0 = nl_local_5.f0;
    const size_t nl_int_25_1 = nl_local_3;
    const _Bool nl_binary_25 = (_Bool)((uintmax_t)nl_int_25_0 == (uintmax_t)nl_int_25_1);
    if (!(nl_binary_25)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const size_t nl_int_30_0 = nl_local_5.f2;
    const size_t nl_int_30_1 = nl_local_4;
    const _Bool nl_binary_30 = (_Bool)((uintmax_t)nl_int_30_0 == (uintmax_t)nl_int_30_1);
    if (!(nl_binary_30)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const size_t nl_int_35_0 = nl_local_5.f1;
    const size_t nl_int_35_1 = ((size_t)UINTMAX_C(8192));
    const _Bool nl_binary_35 = (_Bool)((uintmax_t)nl_int_35_0 == (uintmax_t)nl_int_35_1);
    if (!(nl_binary_35)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

static void nl_fn_11(void)
{
    const size_t nl_actual_2_0 = ((size_t)UINTMAX_C(0));
    const int32_t nl_actual_2_1 = ((int32_t)UINTMAX_C(22));
    const size_t nl_actual_2_2 = ((size_t)UINTMAX_C(131072));
    const size_t nl_actual_2_3 = ((size_t)UINTMAX_C(7));
    nl_fn_10(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2, nl_actual_2_3);
    const size_t nl_actual_8_0 = ((size_t)UINTMAX_C(2047));
    const int32_t nl_actual_8_1 = ((int32_t)UINTMAX_C(22));
    const size_t nl_actual_8_2 = ((size_t)UINTMAX_C(131072));
    const size_t nl_actual_8_3 = ((size_t)UINTMAX_C(7));
    nl_fn_10(nl_actual_8_0, nl_actual_8_1, nl_actual_8_2, nl_actual_8_3);
    const size_t nl_actual_14_0 = ((size_t)UINTMAX_C(2048));
    const int32_t nl_actual_14_1 = ((int32_t)UINTMAX_C(0));
    const size_t nl_actual_14_2 = ((size_t)UINTMAX_C(2048));
    const size_t nl_actual_14_3 = ((size_t)UINTMAX_C(0));
    nl_fn_10(nl_actual_14_0, nl_actual_14_1, nl_actual_14_2, nl_actual_14_3);
    const size_t nl_actual_20_0 = ((size_t)UINTMAX_C(4611686018427389951));
    const int32_t nl_actual_20_1 = ((int32_t)UINTMAX_C(0));
    const size_t nl_actual_20_2 = ((size_t)UINTMAX_C(4611686018427389951));
    const size_t nl_actual_20_3 = ((size_t)UINTMAX_C(0));
    nl_fn_10(nl_actual_20_0, nl_actual_20_1, nl_actual_20_2, nl_actual_20_3);
    const size_t nl_actual_26_0 = ((size_t)UINTMAX_C(4611686018427389952));
    const int32_t nl_actual_26_1 = ((int32_t)UINTMAX_C(22));
    const size_t nl_actual_26_2 = ((size_t)UINTMAX_C(131072));
    const size_t nl_actual_26_3 = ((size_t)UINTMAX_C(7));
    nl_fn_10(nl_actual_26_0, nl_actual_26_1, nl_actual_26_2, nl_actual_26_3);
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
