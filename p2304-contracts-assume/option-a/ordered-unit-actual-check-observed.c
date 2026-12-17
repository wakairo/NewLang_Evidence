#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_12(const size_t nl_local_1);
static size_t nl_fn_10(const size_t nl_local_6, const uint8_t nl_local_7, const size_t nl_local_8);
static void nl_fn_11(void);

static size_t nl_fn_12(const size_t nl_local_1)
{
    (void)nl_local_1;
    return nl_local_1;
}

static size_t nl_fn_10(const size_t nl_local_6, const uint8_t nl_local_7, const size_t nl_local_8)
{
    (void)nl_local_6;
    (void)nl_local_7;
    (void)nl_local_8;
    const _Bool nl_binary_4 = nl_local_6 != ((size_t)UINTMAX_C(0));
    if (!(nl_binary_4)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const size_t nl_binary_9 = nl_local_8 / nl_local_6;
    return nl_binary_9;
}

static void nl_fn_11(void)
{
    const size_t nl_actual_2_0 = ((size_t)UINTMAX_C(6));
    const size_t nl_call_2 = nl_fn_12(nl_actual_2_0);
    const size_t nl_local_2 = nl_call_2;
    (void)nl_local_2;
    const _Bool nl_binary_8 = nl_local_2 == ((size_t)UINTMAX_C(6));
    const _Bool nl_local_3 = nl_binary_8;
    (void)nl_local_3;
    const size_t nl_actual_12_0 = ((size_t)UINTMAX_C(3));
    const size_t nl_call_12 = nl_fn_12(nl_actual_12_0);
    const size_t nl_actual_11_0 = nl_call_12;
    if (!(nl_local_3)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_actual_11_1 = 0;
    const size_t nl_actual_16_0 = ((size_t)UINTMAX_C(24));
    const size_t nl_call_16 = nl_fn_12(nl_actual_16_0);
    const size_t nl_actual_11_2 = nl_call_16;
    const size_t nl_call_11 = nl_fn_10(nl_actual_11_0, nl_actual_11_1, nl_actual_11_2);
    const size_t nl_local_9 = nl_call_11;
    if (nl_local_9 != 8) abort();
    (void)nl_local_9;
    (void)nl_local_9;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
