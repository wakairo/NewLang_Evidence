#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static uint8_t nl_fn_12(const size_t nl_local_2);
static size_t nl_fn_13(const uint8_t nl_local_4);
static void nl_fn_11(const uint8_t nl_local_13);
static void nl_fn_10(void);

static uint8_t nl_fn_12(const size_t nl_local_2)
{
    (void)nl_local_2;
    const _Bool nl_binary_4 = nl_local_2 < ((size_t)UINTMAX_C(80));
    uint8_t nl_if_value_1_5;
    if (nl_binary_4) {
        nl_if_value_1_5 = 27;
    } else {
        nl_if_value_1_5 = 203;
    }
    return nl_if_value_1_5;
}

static size_t nl_fn_13(const uint8_t nl_local_4)
{
    (void)nl_local_4;
    const size_t nl_local_5 = (size_t)nl_local_4;
    (void)nl_local_5;
    return nl_local_5;
}

static void nl_fn_11(const uint8_t nl_local_13)
{
    (void)nl_local_13;
    const uint8_t nl_local_14 = nl_local_13;
    (void)nl_local_14;
    (void)nl_local_14;
    return;
}

static void nl_fn_10(void)
{
    const size_t nl_local_1 = ((size_t)UINTMAX_C(80));
    (void)nl_local_1;
    const size_t nl_actual_5_0 = nl_local_1;
    const uint8_t nl_call_5 = nl_fn_12(nl_actual_5_0);
    const uint8_t nl_local_3 = nl_call_5;
    (void)nl_local_3;
    const uint8_t nl_actual_9_0 = nl_local_3;
    const size_t nl_call_9 = nl_fn_13(nl_actual_9_0);
    const size_t nl_local_6 = nl_call_9;
    (void)nl_local_6;
    const size_t nl_local_7 = nl_local_6;
    (void)nl_local_7;
    const size_t nl_local_8 = ((size_t)UINTMAX_C(128));
    (void)nl_local_8;
    const _Bool nl_binary_21 = nl_local_8 < nl_local_7;
    const _Bool nl_local_9 = nl_binary_21;
    (void)nl_local_9;
    const _Bool nl_local_10 = nl_local_9;
    (void)nl_local_10;
    uint8_t nl_if_value_1_28;
    if (nl_local_10) {
        nl_if_value_1_28 = 61;
    } else {
        nl_if_value_1_28 = 179;
    }
    const uint8_t nl_local_11 = nl_if_value_1_28;
    (void)nl_local_11;
    const uint8_t nl_local_12 = nl_local_11;
    (void)nl_local_12;
    const uint8_t nl_actual_34_0 = nl_local_3;
    nl_fn_11(nl_actual_34_0);
    const uint8_t nl_local_15 = nl_local_12;
    (void)nl_local_15;
    const uint8_t nl_local_16 = nl_local_11;
    (void)nl_local_16;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
