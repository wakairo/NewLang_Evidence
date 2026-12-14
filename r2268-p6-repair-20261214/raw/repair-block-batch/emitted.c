#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_12(const size_t nl_local_3, const size_t nl_local_4, const _Bool nl_local_5);
static uint8_t nl_fn_11(void);
static void nl_fn_10(void);

static size_t nl_fn_12(const size_t nl_local_3, const size_t nl_local_4, const _Bool nl_local_5)
{
    (void)nl_local_3;
    (void)nl_local_4;
    (void)nl_local_5;
    const size_t nl_local_6 = nl_local_4;
    (void)nl_local_6;
    const _Bool nl_binary_7 = nl_local_4 == ((size_t)UINTMAX_C(0));
    size_t nl_if_value_1_8;
    if (nl_binary_7) {
        nl_if_value_1_8 = ((size_t)UINTMAX_C(0));
    } else {
        size_t nl_block_result_2;
        {
            const size_t nl_local_7 = nl_local_6;
            (void)nl_local_7;
            nl_block_result_2 = nl_local_7;
        }
        const size_t nl_local_8 = nl_block_result_2;
        (void)nl_local_8;
        size_t nl_if_value_2_10;
        if (nl_local_5) {
            const size_t nl_binary_4 = nl_local_3 / nl_local_8;
            nl_if_value_2_10 = nl_binary_4;
        } else {
            const size_t nl_binary_4 = nl_local_3 % nl_local_8;
            nl_if_value_2_10 = nl_binary_4;
        }
        nl_if_value_1_8 = nl_if_value_2_10;
    }
    return nl_if_value_1_8;
}

static uint8_t nl_fn_11(void)
{
    const _Bool nl_binary_4 = ((size_t)UINTMAX_C(2)) == ((size_t)UINTMAX_C(2));
    const _Bool nl_local_1 = nl_binary_4;
    (void)nl_local_1;
    const _Bool nl_binary_9 = ((size_t)UINTMAX_C(2)) == ((size_t)UINTMAX_C(3));
    const _Bool nl_local_2 = nl_binary_9;
    (void)nl_local_2;
    const size_t nl_actual_12_0 = ((size_t)UINTMAX_C(43));
    const size_t nl_actual_12_1 = ((size_t)UINTMAX_C(8));
    const _Bool nl_actual_12_2 = nl_local_1;
    const size_t nl_call_12 = nl_fn_12(nl_actual_12_0, nl_actual_12_1, nl_actual_12_2);
    const size_t nl_local_7 = nl_call_12;
    (void)nl_local_7;
    const size_t nl_actual_18_0 = ((size_t)UINTMAX_C(43));
    const size_t nl_actual_18_1 = ((size_t)UINTMAX_C(8));
    const _Bool nl_actual_18_2 = nl_local_2;
    const size_t nl_call_18 = nl_fn_12(nl_actual_18_0, nl_actual_18_1, nl_actual_18_2);
    const size_t nl_local_12 = nl_call_18;
    (void)nl_local_12;
    const size_t nl_actual_24_0 = ((size_t)UINTMAX_C(43));
    const size_t nl_actual_24_1 = ((size_t)UINTMAX_C(0));
    const _Bool nl_actual_24_2 = nl_local_2;
    const size_t nl_call_24 = nl_fn_12(nl_actual_24_0, nl_actual_24_1, nl_actual_24_2);
    const size_t nl_local_17 = nl_call_24;
    (void)nl_local_17;
    const _Bool nl_binary_32 = nl_local_7 == ((size_t)UINTMAX_C(5));
    uint8_t nl_if_value_1_33;
    if (nl_binary_32) {
        const _Bool nl_binary_4 = nl_local_12 == ((size_t)UINTMAX_C(3));
        uint8_t nl_if_value_2_5;
        if (nl_binary_4) {
            const _Bool nl_binary_4 = nl_local_17 == ((size_t)UINTMAX_C(0));
            uint8_t nl_if_value_3_5;
            if (nl_binary_4) {
                nl_if_value_3_5 = 0;
            } else {
                nl_if_value_3_5 = 3;
            }
            nl_if_value_2_5 = nl_if_value_3_5;
        } else {
            nl_if_value_2_5 = 2;
        }
        nl_if_value_1_33 = nl_if_value_2_5;
    } else {
        nl_if_value_1_33 = 1;
    }
    return nl_if_value_1_33;
}

static void nl_fn_10(void)
{
    const uint8_t nl_call_2 = nl_fn_11();
    (void)nl_call_2;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
