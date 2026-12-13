#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static uint8_t nl_fn_11(const _Bool nl_local_3, const uint8_t nl_local_4, const uint8_t nl_local_5);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const _Bool nl_local_3, const uint8_t nl_local_4, const uint8_t nl_local_5)
{
    (void)nl_local_3;
    (void)nl_local_4;
    (void)nl_local_5;
    if (nl_local_3) {
        {
            return nl_local_4;
        }
    } else {
        {
            return nl_local_5;
        }
    }
}

static void nl_fn_10(void)
{
    const _Bool nl_binary_4 = ((size_t)UINTMAX_C(3)) < ((size_t)UINTMAX_C(8));
    const _Bool nl_local_1 = nl_binary_4;
    (void)nl_local_1;
    const _Bool nl_binary_9 = ((size_t)UINTMAX_C(8)) < ((size_t)UINTMAX_C(3));
    const _Bool nl_local_2 = nl_binary_9;
    (void)nl_local_2;
    const _Bool nl_actual_12_0 = nl_local_1;
    const uint8_t nl_actual_12_1 = 229;
    const uint8_t nl_actual_12_2 = 61;
    const uint8_t nl_call_12 = nl_fn_11(nl_actual_12_0, nl_actual_12_1, nl_actual_12_2);
    const uint8_t nl_local_6 = nl_call_12;
    (void)nl_local_6;
    const _Bool nl_actual_18_0 = nl_local_2;
    const uint8_t nl_actual_18_1 = 229;
    const uint8_t nl_actual_18_2 = 61;
    const uint8_t nl_call_18 = nl_fn_11(nl_actual_18_0, nl_actual_18_1, nl_actual_18_2);
    const uint8_t nl_local_10 = nl_call_18;
    (void)nl_local_10;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
