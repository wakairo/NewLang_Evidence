#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(UINT16_MAX == 65535 && sizeof(uint16_t) == 2 && _Alignof(uint16_t) == 2, "NewLang requires the checked u16 target layout");
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    size_t nl_block_result_2;
    {
        const uint16_t nl_local_1 = ((uint16_t)UINT16_C(9));
        (void)nl_local_1;
        nl_block_result_2 = ((size_t)(nl_local_1));
    }
    const size_t nl_local_2 = nl_block_result_2;
    (void)nl_local_2;
    size_t nl_loop_value_12;
    size_t nl_loop_carry_12 = ((size_t)UINTMAX_C(65533));
    size_t nl_loop_carry_12_1 = nl_local_2;
    for (;;) {
        const size_t nl_local_3 = nl_loop_carry_12;
        (void)nl_local_3;
        const size_t nl_local_4 = nl_loop_carry_12_1;
        (void)nl_local_4;
        const _Bool nl_binary_4 = nl_local_3 <= ((size_t)UINTMAX_C(65533));
        if (nl_binary_4) {
            const size_t nl_int_4_0 = nl_local_3;
            const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
            const uint16_t nl_local_5 = ((uint16_t)(nl_binary_4));
            (void)nl_local_5;
            (void)nl_local_5;
            const size_t nl_int_12_0 = nl_local_3;
            const size_t nl_int_12_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_12 = (size_t)((uintmax_t)nl_int_12_0 + (uintmax_t)nl_int_12_1);
            const size_t nl_loop_next_14_0 = nl_binary_12;
            const size_t nl_loop_next_14_1 = nl_local_4;
            nl_loop_carry_12 = nl_loop_next_14_0;
            nl_loop_carry_12_1 = nl_loop_next_14_1;
            continue;
        } else {
            const _Bool nl_binary_4 = nl_local_3 <= ((size_t)UINTMAX_C(65534));
            if (nl_binary_4) {
                const size_t nl_int_4_0 = nl_local_3;
                const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                nl_loop_value_12 = ((size_t)(((uint16_t)(nl_binary_4))));
                break;
            } else {
                nl_loop_value_12 = nl_local_4;
                break;
            }
        }
    }
    const size_t nl_local_3 = nl_loop_value_12;
    if (nl_local_3 != 65535) abort();
    (void)nl_local_3;
    (void)nl_local_3;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
