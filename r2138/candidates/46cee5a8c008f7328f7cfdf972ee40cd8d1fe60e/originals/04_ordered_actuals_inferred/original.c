#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
static uint8_t nl_fn_17(const uint8_t nl_local_2);
static uint8_t nl_fn_16(const uint8_t nl_local_4);
static uint8_t nl_fn_15(const uint8_t nl_local_6);
static uint8_t nl_fn_11(const uint8_t nl_local_8, const uint8_t nl_local_9);
static uint8_t nl_fn_10(const uint8_t nl_local_12, const uint8_t nl_local_13);
static uint8_t nl_fn_13(void);
static uint8_t nl_fn_14(void);
static uint8_t nl_fn_18(const uint8_t nl_local_23, const uint8_t nl_local_24);
static void nl_fn_12(void);

static uint8_t nl_fn_17(const uint8_t nl_local_2)
{
    (void)nl_local_2;
    return nl_local_2;
}

static uint8_t nl_fn_16(const uint8_t nl_local_4)
{
    (void)nl_local_4;
    return nl_local_4;
}

static uint8_t nl_fn_15(const uint8_t nl_local_6)
{
    (void)nl_local_6;
    const uint8_t nl_actual_2_0 = nl_local_6;
    const uint8_t nl_call_2 = nl_fn_17(nl_actual_2_0);
    (void)nl_call_2;
    return 167;
}

static uint8_t nl_fn_11(const uint8_t nl_local_8, const uint8_t nl_local_9)
{
    (void)nl_local_8;
    (void)nl_local_9;
    const uint8_t nl_actual_2_0 = nl_local_8;
    const uint8_t nl_call_2 = nl_fn_17(nl_actual_2_0);
    (void)nl_call_2;
    return nl_local_9;
}

static uint8_t nl_fn_10(const uint8_t nl_local_12, const uint8_t nl_local_13)
{
    (void)nl_local_12;
    (void)nl_local_13;
    const uint8_t nl_actual_2_0 = nl_local_13;
    const uint8_t nl_call_2 = nl_fn_17(nl_actual_2_0);
    (void)nl_call_2;
    return nl_local_12;
}

static uint8_t nl_fn_13(void)
{
    const uint8_t nl_local_1 = 53;
    (void)nl_local_1;
    const uint8_t nl_actual_5_0 = nl_local_1;
    const uint8_t nl_call_5 = nl_fn_17(nl_actual_5_0);
    const uint8_t nl_local_3 = nl_call_5;
    (void)nl_local_3;
    const uint8_t nl_actual_10_0 = nl_local_1;
    const uint8_t nl_call_10 = nl_fn_16(nl_actual_10_0);
    const uint8_t nl_actual_9_0 = nl_call_10;
    const uint8_t nl_actual_13_0 = nl_local_3;
    const uint8_t nl_call_13 = nl_fn_17(nl_actual_13_0);
    const uint8_t nl_actual_12_0 = nl_call_13;
    const uint8_t nl_call_12 = nl_fn_15(nl_actual_12_0);
    const uint8_t nl_actual_9_1 = nl_call_12;
    const uint8_t nl_call_9 = nl_fn_11(nl_actual_9_0, nl_actual_9_1);
    const uint8_t nl_local_11 = nl_call_9;
    (void)nl_local_11;
    const uint8_t nl_actual_17_0 = nl_local_11;
    const uint8_t nl_actual_17_1 = nl_local_1;
    const uint8_t nl_call_17 = nl_fn_10(nl_actual_17_0, nl_actual_17_1);
    (void)nl_call_17;
    return nl_local_11;
}

static uint8_t nl_fn_14(void)
{
    const uint8_t nl_actual_3_0 = 79;
    const uint8_t nl_call_3 = nl_fn_16(nl_actual_3_0);
    const uint8_t nl_actual_2_0 = nl_call_3;
    const uint8_t nl_actual_5_0 = 19;
    const uint8_t nl_call_5 = nl_fn_15(nl_actual_5_0);
    const uint8_t nl_actual_2_1 = nl_call_5;
    const uint8_t nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1);
    return nl_call_2;
}

static uint8_t nl_fn_18(const uint8_t nl_local_23, const uint8_t nl_local_24)
{
    (void)nl_local_23;
    (void)nl_local_24;
    const uint8_t nl_actual_2_0 = nl_local_24;
    const uint8_t nl_actual_2_1 = nl_local_23;
    const uint8_t nl_call_2 = nl_fn_11(nl_actual_2_0, nl_actual_2_1);
    const uint8_t nl_local_28 = nl_call_2;
    (void)nl_local_28;
    const uint8_t nl_actual_7_0 = nl_local_23;
    const uint8_t nl_actual_7_1 = nl_local_24;
    const uint8_t nl_call_7 = nl_fn_11(nl_actual_7_0, nl_actual_7_1);
    (void)nl_call_7;
    return nl_local_28;
}

static void nl_fn_12(void)
{
    const uint8_t nl_call_2 = nl_fn_13();
    const uint8_t nl_local_15 = nl_call_2;
    (void)nl_local_15;
    const uint8_t nl_call_5 = nl_fn_14();
    const uint8_t nl_local_22 = nl_call_5;
    (void)nl_local_22;
    const uint8_t nl_actual_8_0 = nl_local_15;
    const uint8_t nl_actual_8_1 = nl_local_22;
    const uint8_t nl_call_8 = nl_fn_18(nl_actual_8_0, nl_actual_8_1);
    const uint8_t nl_local_32 = nl_call_8;
    (void)nl_local_32;
    (void)nl_local_32;
    return;
}

int main(void)
{
    nl_fn_12();
    return 0;
}
