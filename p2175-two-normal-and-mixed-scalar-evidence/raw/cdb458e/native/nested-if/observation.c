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
typedef struct { uint8_t f0; uint8_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 1, "NewLang nominal field layout");
static nl_type_10 nl_fn_10(const _Bool nl_local_4, const _Bool nl_local_5, const nl_type_10 nl_local_6);
static void nl_fn_11(void);

static nl_type_10 nl_fn_10(const _Bool nl_local_4, const _Bool nl_local_5, const nl_type_10 nl_local_6)
{
    (void)nl_local_4;
    (void)nl_local_5;
    (void)nl_local_6;
    nl_type_10 nl_if_value_1_3;
    if (nl_local_4) {
        nl_type_10 nl_if_value_2_3;
        if (nl_local_5) {
            nl_if_value_2_3 = nl_local_6;
        } else {
            const uint8_t nl_member_4 = 74;
            const uint8_t nl_member_6 = 52;
            const nl_type_10 nl_product_2 = { .f1 = nl_member_4, .f0 = nl_member_6, };
            nl_if_value_2_3 = nl_product_2;
        }
        nl_if_value_1_3 = nl_if_value_2_3;
    } else {
        const uint8_t nl_member_4 = 91;
        const uint8_t nl_member_6 = 22;
        const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
        nl_if_value_1_3 = nl_product_2;
    }
    return nl_if_value_1_3;
}

static void nl_fn_11(void)
{
    const _Bool nl_binary_4 = ((size_t)UINTMAX_C(3)) == ((size_t)UINTMAX_C(3));
    const _Bool nl_local_1 = nl_binary_4;
    (void)nl_local_1;
    const _Bool nl_binary_9 = ((size_t)UINTMAX_C(3)) == ((size_t)UINTMAX_C(5));
    const _Bool nl_local_2 = nl_binary_9;
    (void)nl_local_2;
    const uint8_t nl_member_14 = 19;
    const uint8_t nl_member_16 = 43;
    const nl_type_10 nl_product_12 = { .f0 = nl_member_14, .f1 = nl_member_16, };
    const nl_type_10 nl_local_3 = nl_product_12;
    (void)nl_local_3;
    const _Bool nl_actual_19_0 = nl_local_1;
    const _Bool nl_actual_19_1 = nl_local_1;
    const nl_type_10 nl_actual_19_2 = nl_local_3;
    const nl_type_10 nl_call_19 = nl_fn_10(nl_actual_19_0, nl_actual_19_1, nl_actual_19_2);
    const nl_type_10 nl_local_7 = nl_call_19;
    (void)nl_local_7;
    const _Bool nl_actual_25_0 = nl_local_1;
    const _Bool nl_actual_25_1 = nl_local_2;
    const nl_type_10 nl_actual_25_2 = nl_local_3;
    const nl_type_10 nl_call_25 = nl_fn_10(nl_actual_25_0, nl_actual_25_1, nl_actual_25_2);
    const nl_type_10 nl_local_11 = nl_call_25;
    (void)nl_local_11;
    const _Bool nl_actual_31_0 = nl_local_2;
    const _Bool nl_actual_31_1 = nl_local_1;
    const nl_type_10 nl_actual_31_2 = nl_local_3;
    const nl_type_10 nl_call_31 = nl_fn_10(nl_actual_31_0, nl_actual_31_1, nl_actual_31_2);
    const nl_type_10 nl_local_15 = nl_call_31;
    (void)nl_local_15;
    const uint8_t nl_local_16 = nl_local_7.f0;
    (void)nl_local_16;
    const uint8_t nl_local_17 = nl_local_7.f1;
    (void)nl_local_17;
    const uint8_t nl_local_18 = nl_local_11.f0;
    (void)nl_local_18;
    const uint8_t nl_local_19 = nl_local_11.f1;
    (void)nl_local_19;
    const uint8_t nl_local_20 = nl_local_15.f0;
    (void)nl_local_20;
    const uint8_t nl_local_21 = nl_local_15.f1;
    (void)nl_local_21;
    printf("%ju,%ju,%ju,%ju,%ju,%ju,%ju,%ju\n", (uintmax_t)nl_local_1, (uintmax_t)nl_local_2, (uintmax_t)nl_local_16, (uintmax_t)nl_local_17, (uintmax_t)nl_local_18, (uintmax_t)nl_local_19, (uintmax_t)nl_local_20, (uintmax_t)nl_local_21);
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
