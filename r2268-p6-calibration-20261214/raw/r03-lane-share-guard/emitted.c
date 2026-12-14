#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_10(const size_t nl_local_1, const size_t nl_local_2);
static uint8_t nl_fn_12(void);
static void nl_fn_11(void);

static size_t nl_fn_10(const size_t nl_local_1, const size_t nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    const size_t nl_local_3 = nl_local_2;
    (void)nl_local_3;
    const _Bool nl_binary_7 = nl_local_2 == ((size_t)UINTMAX_C(0));
    size_t nl_if_value_1_8;
    if (nl_binary_7) {
        nl_if_value_1_8 = ((size_t)UINTMAX_C(0));
    } else {
        const _Bool nl_binary_4 = nl_local_1 == ((size_t)UINTMAX_C(0));
        size_t nl_if_value_2_5;
        if (nl_binary_4) {
            nl_if_value_2_5 = ((size_t)UINTMAX_C(0));
        } else {
            const size_t nl_binary_4 = nl_local_1 / nl_local_3;
            nl_if_value_2_5 = nl_binary_4;
        }
        nl_if_value_1_8 = nl_if_value_2_5;
    }
    return nl_if_value_1_8;
}

static uint8_t nl_fn_12(void)
{
    const size_t nl_actual_2_0 = ((size_t)UINTMAX_C(29));
    const size_t nl_actual_2_1 = ((size_t)UINTMAX_C(6));
    const size_t nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1);
    const size_t nl_local_4 = nl_call_2;
    (void)nl_local_4;
    const size_t nl_actual_7_0 = ((size_t)UINTMAX_C(29));
    const size_t nl_actual_7_1 = ((size_t)UINTMAX_C(0));
    const size_t nl_call_7 = nl_fn_10(nl_actual_7_0, nl_actual_7_1);
    const size_t nl_local_8 = nl_call_7;
    (void)nl_local_8;
    const size_t nl_actual_12_0 = ((size_t)UINTMAX_C(0));
    const size_t nl_actual_12_1 = ((size_t)UINTMAX_C(6));
    const size_t nl_call_12 = nl_fn_10(nl_actual_12_0, nl_actual_12_1);
    const size_t nl_local_12 = nl_call_12;
    (void)nl_local_12;
    const _Bool nl_binary_19 = nl_local_4 == ((size_t)UINTMAX_C(4));
    uint8_t nl_if_value_1_20;
    if (nl_binary_19) {
        const _Bool nl_binary_4 = nl_local_8 == ((size_t)UINTMAX_C(0));
        uint8_t nl_if_value_2_5;
        if (nl_binary_4) {
            const _Bool nl_binary_4 = nl_local_12 == ((size_t)UINTMAX_C(0));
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
        nl_if_value_1_20 = nl_if_value_2_5;
    } else {
        nl_if_value_1_20 = 1;
    }
    return nl_if_value_1_20;
}

static void nl_fn_11(void)
{
    const uint8_t nl_call_2 = nl_fn_12();
    (void)nl_call_2;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
