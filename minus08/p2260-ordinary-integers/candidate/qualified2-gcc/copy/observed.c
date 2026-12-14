#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_11(const size_t nl_local_5);
static size_t nl_fn_12(const size_t nl_local_1, const size_t nl_local_2);
static size_t nl_fn_13(const size_t nl_local_16, const size_t nl_local_17);
static void nl_fn_10(void);

static size_t nl_fn_11(const size_t nl_local_5)
{
    (void)nl_local_5;
    return nl_local_5;
}

static size_t nl_fn_12(const size_t nl_local_1, const size_t nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    const size_t nl_local_3 = nl_local_2;
    (void)nl_local_3;
    const size_t nl_local_4 = nl_local_3;
    (void)nl_local_4;
    const _Bool nl_binary_10 = nl_local_2 == ((size_t)UINTMAX_C(0));
    size_t nl_if_value_1_11;
    if (nl_binary_10) {
        nl_if_value_1_11 = ((size_t)UINTMAX_C(0));
    } else {
        const _Bool nl_binary_4 = nl_local_1 == ((size_t)UINTMAX_C(0));
        size_t nl_if_value_2_5;
        if (nl_binary_4) {
            nl_if_value_2_5 = ((size_t)UINTMAX_C(0));
        } else {
            const size_t nl_actual_2_0 = nl_local_1;
            const size_t nl_call_2 = nl_fn_11(nl_actual_2_0);
            const size_t nl_binary_5 = nl_call_2 / nl_local_4;
            nl_if_value_2_5 = nl_binary_5;
        }
        nl_if_value_1_11 = nl_if_value_2_5;
    }
    return nl_if_value_1_11;
}

static size_t nl_fn_13(const size_t nl_local_16, const size_t nl_local_17)
{
    (void)nl_local_16;
    (void)nl_local_17;
    const size_t nl_local_18 = nl_local_17;
    (void)nl_local_18;
    const _Bool nl_binary_7 = ((size_t)UINTMAX_C(0)) != nl_local_18;
    size_t nl_if_value_1_8;
    if (nl_binary_7) {
        const size_t nl_binary_4 = nl_local_16 % nl_local_17;
        nl_if_value_1_8 = nl_binary_4;
    } else {
        nl_if_value_1_8 = ((size_t)UINTMAX_C(0));
    }
    return nl_if_value_1_8;
}

static void nl_fn_10(void)
{
    const size_t nl_actual_2_0 = ((size_t)UINTMAX_C(29));
    const size_t nl_actual_2_1 = ((size_t)UINTMAX_C(6));
    const size_t nl_call_2 = nl_fn_12(nl_actual_2_0, nl_actual_2_1);
    const size_t nl_local_5 = nl_call_2;
    if (nl_local_5 != 4) abort();
    (void)nl_local_5;
    const size_t nl_actual_7_0 = ((size_t)UINTMAX_C(29));
    const size_t nl_actual_7_1 = ((size_t)UINTMAX_C(0));
    const size_t nl_call_7 = nl_fn_12(nl_actual_7_0, nl_actual_7_1);
    const size_t nl_local_10 = nl_call_7;
    if (nl_local_10 != 0) abort();
    (void)nl_local_10;
    const size_t nl_actual_12_0 = ((size_t)UINTMAX_C(0));
    const size_t nl_actual_12_1 = ((size_t)UINTMAX_C(6));
    const size_t nl_call_12 = nl_fn_12(nl_actual_12_0, nl_actual_12_1);
    const size_t nl_local_15 = nl_call_12;
    if (nl_local_15 != 0) abort();
    (void)nl_local_15;
    const size_t nl_actual_17_0 = ((size_t)UINTMAX_C(29));
    const size_t nl_actual_17_1 = ((size_t)UINTMAX_C(6));
    const size_t nl_call_17 = nl_fn_13(nl_actual_17_0, nl_actual_17_1);
    const size_t nl_local_19 = nl_call_17;
    if (nl_local_19 != 5) abort();
    (void)nl_local_19;
    const size_t nl_actual_22_0 = ((size_t)UINTMAX_C(29));
    const size_t nl_actual_22_1 = ((size_t)UINTMAX_C(0));
    const size_t nl_call_22 = nl_fn_13(nl_actual_22_0, nl_actual_22_1);
    const size_t nl_local_23 = nl_call_22;
    if (nl_local_23 != 0) abort();
    (void)nl_local_23;
    const size_t nl_actual_27_0 = ((size_t)UINTMAX_C(1));
    const size_t nl_call_27 = nl_fn_11(nl_actual_27_0);
    const size_t nl_int_30_0 = nl_call_27;
    const size_t nl_int_30_1 = ((size_t)UINTMAX_C(2));
    const size_t nl_binary_30 = (size_t)((uintmax_t)nl_int_30_0 + (uintmax_t)nl_int_30_1);
    const size_t nl_local_25 = nl_binary_30;
    if (nl_local_25 != 3) abort();
    (void)nl_local_25;
    const size_t nl_actual_33_0 = ((size_t)UINTMAX_C(1));
    const size_t nl_call_33 = nl_fn_11(nl_actual_33_0);
    const size_t nl_int_37_0 = nl_call_33;
    const size_t nl_actual_35_0 = ((size_t)UINTMAX_C(2));
    const size_t nl_call_35 = nl_fn_11(nl_actual_35_0);
    const size_t nl_int_37_1 = nl_call_35;
    const _Bool nl_binary_37 = (_Bool)((uintmax_t)nl_int_37_0 < (uintmax_t)nl_int_37_1);
    const _Bool nl_local_28 = nl_binary_37;
    if (nl_local_28 != 1) abort();
    (void)nl_local_28;
    (void)nl_local_5;
    (void)nl_local_10;
    (void)nl_local_15;
    (void)nl_local_19;
    (void)nl_local_23;
    (void)nl_local_25;
    (void)nl_local_28;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
