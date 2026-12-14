#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

static size_t nl_fn_10(const size_t nl_local_1, const size_t nl_local_2);
static void nl_fn_11(void);

static size_t nl_fn_10(const size_t nl_local_1, const size_t nl_local_2)
{
    (void)nl_local_1;
    (void)nl_local_2;
    const size_t nl_local_3 = ((size_t)UINTMAX_C(0));
    (void)nl_local_3;
    const size_t nl_local_4 = nl_local_2;
    (void)nl_local_4;
    size_t nl_block_result_8;
    {
        nl_block_result_8 = nl_local_3;
    }
    const size_t nl_int_11_0 = nl_block_result_8;
    const size_t nl_int_11_1 = nl_local_2;
    const _Bool nl_binary_11 = (_Bool)((uintmax_t)nl_int_11_0 == (uintmax_t)nl_int_11_1);
    if (nl_binary_11) {
        return ((size_t)UINTMAX_C(17));
    } else {
    }
    const size_t nl_left_19 = nl_local_1;
    size_t nl_block_result_17;
    {
        nl_block_result_17 = nl_local_4;
    }
    const size_t nl_binary_19 = nl_left_19 / nl_block_result_17;
    return nl_binary_19;
}

static void nl_fn_11(void)
{
    const size_t nl_actual_2_0 = ((size_t)UINTMAX_C(29));
    const size_t nl_actual_2_1 = ((size_t)UINTMAX_C(6));
    const size_t nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1);
    const size_t nl_local_5 = nl_call_2;
    if (nl_local_5 != 4) abort();
    (void)nl_local_5;
    const size_t nl_actual_7_0 = ((size_t)UINTMAX_C(29));
    const size_t nl_actual_7_1 = ((size_t)UINTMAX_C(0));
    const size_t nl_call_7 = nl_fn_10(nl_actual_7_0, nl_actual_7_1);
    const size_t nl_local_10 = nl_call_7;
    if (nl_local_10 != 17) abort();
    (void)nl_local_10;
    (void)nl_local_5;
    (void)nl_local_10;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
