/* North Star V0/V1/AVS Checked-C reference output. */
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

typedef struct { uint8_t f0; uint8_t f1; } nl_type_10;

static void nl_fn_10(void);
static _Bool nl_fn_11(size_t nl_local_6, size_t nl_local_7);

static void nl_fn_10(void)
{
    nl_type_10 nl_local_1 = { .f0 = 62, .f1 = 211, };
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(203));
    (void)nl_local_2;
    const size_t nl_local_3 = ((size_t)UINTMAX_C(150));
    (void)nl_local_3;
    const size_t nl_local_4 = (nl_local_2 - nl_local_3);
    (void)nl_local_4;
    const size_t nl_local_5 = ((size_t)UINTMAX_C(54));
    (void)nl_local_5;
    const _Bool nl_call_23 = nl_fn_11(nl_local_4, nl_local_5);
    (void)nl_call_23;
    const _Bool nl_local_8 = nl_call_23;
    (void)nl_local_8;
    const _Bool nl_local_9 = nl_local_8;
    (void)nl_local_9;
    uint8_t nl_if_result_32;
    if (nl_local_9) {
        (void)0;
        return;
    } else {
        uint8_t nl_loan_result_1;
        {
            uint8_t *const nl_local_10 = &nl_local_1.f0;
            (void)nl_local_10;
            const uint8_t nl_replace_old_4 = *nl_local_10;
            *nl_local_10 = 173;
            nl_loan_result_1 = nl_replace_old_4;
        }
        (void)nl_loan_result_1;
        nl_if_result_32 = nl_loan_result_1;
    }
    const uint8_t nl_local_11 = nl_if_result_32;
    (void)nl_local_11;
    const uint8_t nl_local_12 = nl_local_1.f0;
    (void)nl_local_12;
    const uint8_t nl_local_13 = nl_local_1.f1;
    (void)nl_local_13;
    (void)nl_local_11;
    (void)nl_local_12;
    (void)nl_local_13;
    (void)0;
}

static _Bool nl_fn_11(size_t nl_local_6, size_t nl_local_7)
{
    (void)nl_local_6;
    const size_t nl_less_left_2 = nl_local_6;
    const size_t nl_less_right_2 = nl_local_7;
    return (nl_less_left_2 < nl_less_right_2);
}

int main(void)
{
    nl_fn_10();
    return 0;
}
