#include <stdio.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_11(const size_t nl_local_3);
static void nl_fn_10(void);

static size_t nl_fn_11(const size_t nl_local_3)
{
    (void)nl_local_3;
    const size_t nl_local_4 = nl_local_3;
    (void)nl_local_4;
    const _Bool nl_binary_7 = nl_local_4 < ((size_t)UINTMAX_C(497));
    size_t nl_if_value_1_8;
    if (nl_binary_7) {
        const size_t nl_int_4_0 = nl_local_3;
        const size_t nl_int_4_1 = ((size_t)UINTMAX_C(16));
        const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
        const size_t nl_local_5 = nl_binary_4;
        (void)nl_local_5;
        nl_if_value_1_8 = nl_local_5;
    } else {
        nl_if_value_1_8 = nl_local_3;
    }
    return nl_if_value_1_8;
}

static void nl_fn_10(void)
{
    const size_t nl_local_1 = ((size_t)UINTMAX_C(1));
    (void)nl_local_1;
    const _Bool nl_binary_7 = nl_local_1 < ((size_t)UINTMAX_C(2));
    size_t nl_if_value_1_8;
    if (nl_binary_7) {
        nl_if_value_1_8 = ((size_t)UINTMAX_C(496));
    } else {
        nl_if_value_1_8 = ((size_t)UINTMAX_C(497));
    }
    const size_t nl_local_2 = nl_if_value_1_8;
    (void)nl_local_2;
    const size_t nl_actual_11_0 = nl_local_2;
    const size_t nl_call_11 = nl_fn_11(nl_actual_11_0);
    const size_t nl_local_5 = nl_call_11;
    (void)nl_local_5;
    const _Bool nl_binary_17 = nl_local_5 < ((size_t)UINTMAX_C(504));
    size_t nl_if_value_1_18;
    if (nl_binary_17) {
        nl_if_value_1_18 = ((size_t)UINTMAX_C(7));
    } else {
        nl_if_value_1_18 = ((size_t)UINTMAX_C(9));
    }
    const size_t nl_local_6 = nl_if_value_1_18;
    (void)nl_local_6;
    const size_t nl_local_7 = nl_local_6;
    (void)nl_local_7;
    (void)nl_local_7;
    printf("size=%zu queue=%zu selected=%zu\n", nl_local_5, nl_local_6, nl_local_7);
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
