#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

typedef struct { uint8_t f0; uint8_t f1; } nl_type_10;

static uint8_t nl_fn_11(const nl_type_10 nl_local_5, const _Bool nl_local_6);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const nl_type_10 nl_local_5, const _Bool nl_local_6)
{
    (void)nl_local_5;
    (void)nl_local_6;
    return nl_local_5.f1;
}

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 208;
    const uint8_t nl_member_6 = 31;
    const nl_type_10 nl_product_2 = { .f1 = nl_member_4, .f0 = nl_member_6, };
    const nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(7));
    (void)nl_local_2;
    const size_t nl_local_3 = ((size_t)UINTMAX_C(8));
    (void)nl_local_3;
    const _Bool nl_binary_17 = nl_local_2 < nl_local_3;
    const _Bool nl_local_4 = nl_binary_17;
    (void)nl_local_4;
    const nl_type_10 nl_actual_20_0 = nl_local_1;
    const _Bool nl_actual_20_1 = nl_local_4;
    const uint8_t nl_call_20 = nl_fn_11(nl_actual_20_0, nl_actual_20_1);
    const uint8_t nl_local_7 = nl_call_20;
    (void)nl_local_7;
    const uint8_t nl_local_8 = nl_local_1.f1;
    (void)nl_local_8;
    const uint8_t nl_local_9 = nl_local_1.f0;
    (void)nl_local_9;
    const uint8_t nl_local_10 = nl_local_7;
    (void)nl_local_10;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
