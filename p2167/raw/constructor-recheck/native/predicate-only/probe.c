#include <stdint.h>
#include <stdio.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static _Bool nl_fn_10(const size_t nl_local_1, const size_t nl_local_2);
static void nl_fn_11(void);

static _Bool nl_fn_10(const size_t nl_local_1, const size_t nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    const _Bool nl_binary_4 = nl_local_1 < nl_local_2;
    const _Bool nl_local_3 = nl_binary_4;
    (void)nl_local_3;
    printf("%ju,%ju,%ju\n", (uintmax_t)nl_local_1, (uintmax_t)nl_local_2, (uintmax_t)nl_local_3);
    return nl_local_3;
}

static void nl_fn_11(void)
{
    const size_t nl_actual_2_0 = ((size_t)UINTMAX_C(2));
    const size_t nl_actual_2_1 = ((size_t)UINTMAX_C(3));
    const _Bool nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1);
    const _Bool nl_local_4 = nl_call_2;
    (void)nl_local_4;
    const size_t nl_actual_7_0 = ((size_t)UINTMAX_C(3));
    const size_t nl_actual_7_1 = ((size_t)UINTMAX_C(2));
    const _Bool nl_call_7 = nl_fn_10(nl_actual_7_0, nl_actual_7_1);
    const _Bool nl_local_8 = nl_call_7;
    (void)nl_local_8;
    const _Bool nl_local_9 = nl_local_4;
    (void)nl_local_9;
    const _Bool nl_local_10 = nl_local_8;
    (void)nl_local_10;
    printf("%ju,%ju,%ju,%ju\n", (uintmax_t)nl_local_4, (uintmax_t)nl_local_8, (uintmax_t)nl_local_9, (uintmax_t)nl_local_10);
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
