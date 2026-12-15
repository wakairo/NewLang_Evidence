#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static uint8_t nl_fn_10(const uint8_t nl_local_1, const uint8_t nl_local_2, const _Bool nl_local_3);
static void nl_fn_11(void);

static uint8_t nl_fn_10(const uint8_t nl_local_1, const uint8_t nl_local_2, const _Bool nl_local_3)
{
    (void)nl_local_1;
    (void)nl_local_2;
    (void)nl_local_3;
    if (nl_local_3) {
        const uint8_t nl_int_4_0 = nl_local_1;
        const uint8_t nl_int_4_1 = 13;
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 >= (uintmax_t)nl_int_4_1);
        if (!(nl_binary_4)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        const uint8_t nl_int_9_0 = nl_local_2;
        const uint8_t nl_int_9_1 = 9;
        const _Bool nl_binary_9 = (_Bool)((uintmax_t)nl_int_9_0 <= (uintmax_t)nl_int_9_1);
        if (!(nl_binary_9)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
    } else {
        const uint8_t nl_int_4_0 = nl_local_1;
        const uint8_t nl_int_4_1 = 10;
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 >= (uintmax_t)nl_int_4_1);
        if (!(nl_binary_4)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        const uint8_t nl_int_9_0 = nl_local_2;
        const uint8_t nl_int_9_1 = 10;
        const _Bool nl_binary_9 = (_Bool)((uintmax_t)nl_int_9_0 <= (uintmax_t)nl_int_9_1);
        if (!(nl_binary_9)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
    }
    const uint8_t nl_int_7_0 = nl_local_1;
    const uint8_t nl_int_7_1 = nl_local_2;
    const uint8_t nl_binary_7 = (uint8_t)((uintmax_t)nl_int_7_0 - (uintmax_t)nl_int_7_1);
    return nl_binary_7;
}

static void nl_fn_11(void)
{
    const uint8_t nl_actual_2_0 = 10;
    const uint8_t nl_actual_2_1 = 10;
    const _Bool nl_binary_7 = ((size_t)UINTMAX_C(1)) == ((size_t)UINTMAX_C(0));
    const _Bool nl_actual_2_2 = nl_binary_7;
    const uint8_t nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2);
    const uint8_t nl_local_4 = nl_call_2;
    if (nl_local_4 != 0) abort();
    (void)nl_local_4;
    (void)nl_local_4;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
