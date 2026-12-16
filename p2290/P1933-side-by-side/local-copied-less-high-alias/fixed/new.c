/* North Star V0/V1/AVS Checked-C reference output. */
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static void nl_fn_10(void);
static uint8_t nl_fn_12(size_t nl_local_2);
static void nl_fn_11(uint8_t nl_local_11);

static void nl_fn_10(void)
{
    const size_t nl_local_1 = ((size_t)UINTMAX_C(80));
    (void)nl_local_1;
    const uint8_t nl_call_5 = nl_fn_12(nl_local_1);
    (void)nl_call_5;
    const uint8_t nl_local_3 = nl_call_5;
    (void)nl_local_3;
    const size_t nl_local_4 = (size_t)nl_local_3;
    (void)nl_local_4;
    const size_t nl_local_5 = nl_local_4;
    (void)nl_local_5;
    const size_t nl_local_6 = ((size_t)UINTMAX_C(128));
    (void)nl_local_6;
    const size_t nl_less_left_19 = nl_local_6;
    const size_t nl_less_right_19 = nl_local_5;
    const _Bool nl_local_7 = (nl_less_left_19 < nl_less_right_19);
    (void)nl_local_7;
    const _Bool nl_local_8 = nl_local_7;
    (void)nl_local_8;
    const uint8_t nl_local_9 = (nl_local_8 ? 61 : 179);
    (void)nl_local_9;
    const uint8_t nl_local_10 = nl_local_9;
    (void)nl_local_10;
    nl_fn_11(nl_local_10);
    const uint8_t nl_local_13 = nl_local_10;
    (void)nl_local_13;
    const uint8_t nl_local_14 = nl_local_9;
    (void)nl_local_14;
    (void)0;
    return;
}

static uint8_t nl_fn_12(size_t nl_local_2)
{
    (void)nl_local_2;
    const size_t nl_less_left_2 = nl_local_2;
    const size_t nl_less_right_2 = ((size_t)UINTMAX_C(80));
    return ((nl_less_left_2 < nl_less_right_2) ? 27 : 203);
}

static void nl_fn_11(uint8_t nl_local_11)
{
    (void)nl_local_11;
    const uint8_t nl_local_12 = nl_local_11;
    (void)nl_local_12;
    (void)nl_local_12;
    (void)0;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
