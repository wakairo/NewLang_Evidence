#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
static uint8_t *p2208_target;
static unsigned p2208_changes;
/* North Star V0/V1/AVS Checked-C reference output. */
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
typedef struct { uint8_t f0; uint8_t f1; } nl_type_10;

static void nl_fn_10(void);
static uint8_t nl_fn_11(uint8_t *nl_local_4, uint8_t nl_local_5);

static void nl_fn_10(void)
{
    nl_type_10 nl_local_1 = { .f1 = 226, .f0 = 39, };
    (void)nl_local_1;
    p2208_target = &nl_local_1.f0;
    const uint8_t nl_local_2 = 171;
    (void)nl_local_2;
    uint8_t nl_loan_result_1;
    {
        uint8_t *const nl_local_3 = &nl_local_1.f0;
        (void)nl_local_3;
        const uint8_t nl_call_14 = nl_fn_11(nl_local_3, nl_local_2);
        (void)nl_call_14;
        nl_loan_result_1 = nl_call_14;
    }
    (void)nl_loan_result_1;
    const uint8_t nl_local_6 = nl_loan_result_1;
    (void)nl_local_6;
    const uint8_t nl_local_7 = nl_local_1.f0;
    (void)nl_local_7;
    const uint8_t nl_local_8 = nl_local_1.f1;
    (void)nl_local_8;
    const uint8_t nl_local_9 = nl_local_6;
    (void)nl_local_9;
    (void)0;
    printf("%u %u %u %u %u %u %u\n", (unsigned)nl_local_6, (unsigned)nl_local_7, (unsigned)nl_local_8, (unsigned)nl_local_9, (unsigned)nl_local_1.f0, (unsigned)nl_local_1.f1, p2208_changes);
    return;
}

static uint8_t nl_fn_11(uint8_t *nl_local_4, uint8_t nl_local_5)
{
    (void)nl_local_5;
    (void)nl_local_4;
    const uint8_t nl_replace_old_2 = *nl_local_4;
    if (nl_local_4 != p2208_target) abort();
    *nl_local_4 = nl_local_5;
    ++p2208_changes;
    return nl_replace_old_2;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
