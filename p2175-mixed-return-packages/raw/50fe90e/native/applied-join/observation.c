#include <stdint.h>
#include <stdio.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { size_t f0; uint8_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 16 && _Alignof(nl_type_10) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 8, "NewLang nominal field layout");
static nl_type_10 nl_fn_10(const nl_type_10 nl_local_7);
static nl_type_10 nl_fn_12(const nl_type_10 nl_local_4, const size_t nl_local_5, const _Bool nl_local_6);
static void nl_fn_11(void);

static nl_type_10 nl_fn_10(const nl_type_10 nl_local_7)
{
    (void)nl_local_7;
    return nl_local_7;
}

static nl_type_10 nl_fn_12(const nl_type_10 nl_local_4, const size_t nl_local_5, const _Bool nl_local_6)
{
    (void)nl_local_4;
    (void)nl_local_5;
    (void)nl_local_6;
    nl_type_10 nl_if_value_1_4;
    if (nl_local_6) {
        nl_if_value_1_4 = nl_local_4;
    } else {
        const uint8_t nl_member_4 = 37;
        const size_t nl_member_6 = nl_local_5;
        const nl_type_10 nl_product_2 = { .f1 = nl_member_4, .f0 = nl_member_6, };
        nl_if_value_1_4 = nl_product_2;
    }
    const nl_type_10 nl_actual_2_0 = nl_if_value_1_4;
    const nl_type_10 nl_call_2 = nl_fn_10(nl_actual_2_0);
    return nl_call_2;
}

static void nl_fn_11(void)
{
    const _Bool nl_binary_4 = ((size_t)UINTMAX_C(11)) <= ((size_t)UINTMAX_C(17));
    const _Bool nl_local_1 = nl_binary_4;
    (void)nl_local_1;
    const _Bool nl_binary_9 = ((size_t)UINTMAX_C(17)) <= ((size_t)UINTMAX_C(11));
    const _Bool nl_local_2 = nl_binary_9;
    (void)nl_local_2;
    const uint8_t nl_member_14 = 23;
    const size_t nl_member_16 = ((size_t)UINTMAX_C(101));
    const nl_type_10 nl_product_12 = { .f1 = nl_member_14, .f0 = nl_member_16, };
    const nl_type_10 nl_local_3 = nl_product_12;
    (void)nl_local_3;
    const nl_type_10 nl_actual_19_0 = nl_local_3;
    const size_t nl_actual_19_1 = ((size_t)UINTMAX_C(271));
    const _Bool nl_actual_19_2 = nl_local_1;
    const nl_type_10 nl_call_19 = nl_fn_12(nl_actual_19_0, nl_actual_19_1, nl_actual_19_2);
    const nl_type_10 nl_pattern_23 = nl_call_19;
    const size_t nl_local_8 = nl_pattern_23.f0;
    (void)nl_local_8;
    const uint8_t nl_local_9 = nl_pattern_23.f1;
    (void)nl_local_9;
    const nl_type_10 nl_actual_26_0 = nl_local_3;
    const size_t nl_actual_26_1 = ((size_t)UINTMAX_C(911));
    const _Bool nl_actual_26_2 = nl_local_2;
    const nl_type_10 nl_call_26 = nl_fn_12(nl_actual_26_0, nl_actual_26_1, nl_actual_26_2);
    const nl_type_10 nl_local_14 = nl_call_26;
    (void)nl_local_14;
    const size_t nl_local_15 = nl_local_14.f0;
    (void)nl_local_15;
    const uint8_t nl_local_16 = nl_local_14.f1;
    (void)nl_local_16;
    const size_t nl_local_17 = nl_local_3.f0;
    (void)nl_local_17;
    printf("%ju,%ju,%ju,%ju,%ju,%ju,%ju\n", (uintmax_t)nl_local_1, (uintmax_t)nl_local_2, (uintmax_t)nl_local_8, (uintmax_t)nl_local_9, (uintmax_t)nl_local_15, (uintmax_t)nl_local_16, (uintmax_t)nl_local_17);
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
