#include <inttypes.h>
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
typedef struct { uint8_t f0; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
static size_t nl_fn_11(const _Bool nl_local_3);
static size_t nl_fn_12(const size_t nl_local_4);
static void nl_fn_10(void);

static size_t nl_fn_11(const _Bool nl_local_3)
{
    (void)nl_local_3;
    size_t nl_if_value_1_3;
    if (nl_local_3) {
        const size_t nl_binary_4 = ((size_t)UINTMAX_C(23)) / ((size_t)UINTMAX_C(4));
        const size_t nl_local_4 = nl_binary_4;
fprintf(stderr, "R10 %s %ju\n", "division_value", (uintmax_t)(nl_local_4));
        (void)nl_local_4;
        const size_t nl_binary_9 = ((size_t)UINTMAX_C(23)) % ((size_t)UINTMAX_C(4));
        const size_t nl_local_5 = nl_binary_9;
fprintf(stderr, "R10 %s %ju\n", "remainder_value", (uintmax_t)(nl_local_5));
        (void)nl_local_5;
        const size_t nl_binary_14 = nl_local_4 + nl_local_5;
        const size_t nl_local_6 = nl_binary_14;
fprintf(stderr, "R10 %s %ju\n", "then_quantity", (uintmax_t)(nl_local_6));
        (void)nl_local_6;
        nl_if_value_1_3 = nl_local_6;
    } else {
        const size_t nl_binary_4 = ((size_t)UINTMAX_C(10)) - ((size_t)UINTMAX_C(3));
        const size_t nl_local_4 = nl_binary_4;
fprintf(stderr, "R10 %s %ju\n", "subtraction_value", (uintmax_t)(nl_local_4));
        (void)nl_local_4;
        const size_t nl_binary_9 = nl_local_4 * ((size_t)UINTMAX_C(2));
        const size_t nl_local_5 = nl_binary_9;
fprintf(stderr, "R10 %s %ju\n", "else_quantity", (uintmax_t)(nl_local_5));
        (void)nl_local_5;
        nl_if_value_1_3 = nl_local_5;
    }
    return nl_if_value_1_3;
}

static size_t nl_fn_12(const size_t nl_local_4)
{
    (void)nl_local_4;
    return nl_local_4;
}

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 71;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, };
    const nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const uint8_t nl_local_2 = nl_local_1.f0;
fprintf(stderr, "R10 %s %ju\n", "original_code", (uintmax_t)(nl_local_2));
    (void)nl_local_2;
    const _Bool nl_binary_14 = ((size_t)UINTMAX_C(2)) < ((size_t)UINTMAX_C(3));
    const _Bool nl_actual_11_0 = nl_binary_14;
    const size_t nl_call_11 = nl_fn_11(nl_actual_11_0);
    const size_t nl_actual_10_0 = nl_call_11;
    const size_t nl_call_10 = nl_fn_12(nl_actual_10_0);
    const size_t nl_local_5 = nl_call_10;
fprintf(stderr, "R10 %s %ju\n", "forward", (uintmax_t)(nl_local_5));
    (void)nl_local_5;
    const _Bool nl_binary_21 = ((size_t)UINTMAX_C(3)) < ((size_t)UINTMAX_C(2));
    const _Bool nl_actual_18_0 = nl_binary_21;
    const size_t nl_call_18 = nl_fn_11(nl_actual_18_0);
    const size_t nl_actual_17_0 = nl_call_18;
    const size_t nl_call_17 = nl_fn_12(nl_actual_17_0);
    const size_t nl_local_8 = nl_call_17;
fprintf(stderr, "R10 %s %ju\n", "backward", (uintmax_t)(nl_local_8));
    (void)nl_local_8;
    const uint8_t nl_local_9 = nl_local_1.f0;
fprintf(stderr, "R10 %s %ju\n", "preserved_code", (uintmax_t)(nl_local_9));
    (void)nl_local_9;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
