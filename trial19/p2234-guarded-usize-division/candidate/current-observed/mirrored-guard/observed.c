#include <stdio.h>
#include <stdlib.h>
static unsigned divisions, changes;
static size_t measure_division(size_t n, size_t d)
{
    if (n != 62400 || d != 200) abort();
    ++divisions;
    return n / d;
}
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
typedef struct { size_t f0; size_t f1; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 16 && _Alignof(nl_type_11) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 8, "NewLang nominal field layout");
typedef struct { nl_type_10 f0; uint8_t f1; size_t f2; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 32 && _Alignof(nl_type_12) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 16, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f2) == 24, "NewLang nominal field layout");
static nl_type_12 nl_fn_11(nl_type_10 nl_local_6, const nl_type_11 nl_local_7, const _Bool nl_local_8, const size_t nl_local_9);
static void nl_fn_10(void);

static nl_type_12 nl_fn_11(nl_type_10 nl_local_6, const nl_type_11 nl_local_7, const _Bool nl_local_8, const size_t nl_local_9)
{
    (void)nl_local_6;
    (void)nl_local_7;
    (void)nl_local_8;
    (void)nl_local_9;
    const size_t nl_local_10 = nl_local_7.f1;
    (void)nl_local_10;
    const _Bool nl_binary_7 = ((size_t)UINTMAX_C(0)) != nl_local_10;
    if (nl_binary_7) {
    } else {
        const nl_type_10 nl_member_4 = nl_local_6;
        const uint8_t nl_member_6 = 2;
        const size_t nl_member_8 = nl_local_9;
        const nl_type_12 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, .f2 = nl_member_8, };
        return nl_product_2;
    }
    uint8_t nl_if_value_1_13;
    if (nl_local_8) {
        const size_t nl_local_11 = nl_local_7.f0;
        (void)nl_local_11;
        const size_t nl_binary_7 = measure_division(nl_local_11, nl_local_10);
        const size_t nl_local_12 = nl_binary_7;
        (void)nl_local_12;
        {
            size_t *const nl_local_13 = &nl_local_6.f0;
            (void)nl_local_13;
            const size_t nl_incoming_12 = nl_local_12;
            const size_t nl_replace_old_12 = *nl_local_13;
        if (nl_local_13 != &nl_local_6.f0 || nl_replace_old_12 != 625 || nl_incoming_12 != 312) abort();
        ++changes;
            *nl_local_13 = nl_incoming_12;
            (void)nl_replace_old_12;
        }
        nl_if_value_1_13 = 0;
    } else {
        nl_if_value_1_13 = 1;
    }
    const uint8_t nl_local_11 = nl_if_value_1_13;
    (void)nl_local_11;
    const nl_type_10 nl_member_18 = nl_local_6;
    const uint8_t nl_member_20 = nl_local_11;
    const size_t nl_member_22 = nl_local_9;
    const nl_type_12 nl_product_16 = { .f0 = nl_member_18, .f1 = nl_member_20, .f2 = nl_member_22, };
    return nl_product_16;
}

static void nl_fn_10(void)
{
    const size_t nl_member_4 = ((size_t)UINTMAX_C(625));
    const uint8_t nl_member_6 = 2;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    const nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const size_t nl_member_11 = ((size_t)UINTMAX_C(62400));
    const size_t nl_member_13 = ((size_t)UINTMAX_C(200));
    const nl_type_11 nl_product_9 = { .f0 = nl_member_11, .f1 = nl_member_13, };
    const nl_type_11 nl_local_2 = nl_product_9;
    (void)nl_local_2;
    const size_t nl_member_18 = ((size_t)UINTMAX_C(62400));
    const size_t nl_member_20 = ((size_t)UINTMAX_C(0));
    const nl_type_11 nl_product_16 = { .f0 = nl_member_18, .f1 = nl_member_20, };
    const nl_type_11 nl_local_3 = nl_product_16;
    (void)nl_local_3;
    const _Bool nl_binary_25 = ((size_t)UINTMAX_C(0)) < ((size_t)UINTMAX_C(1));
    const _Bool nl_local_4 = nl_binary_25;
    (void)nl_local_4;
    const _Bool nl_binary_30 = ((size_t)UINTMAX_C(1)) < ((size_t)UINTMAX_C(0));
    const _Bool nl_local_5 = nl_binary_30;
    (void)nl_local_5;
    const nl_type_10 nl_actual_33_0 = nl_local_1;
    const nl_type_11 nl_actual_33_1 = nl_local_2;
    const _Bool nl_actual_33_2 = nl_local_4;
    const size_t nl_actual_33_3 = ((size_t)UINTMAX_C(41));
    const nl_type_12 nl_call_33 = nl_fn_11(nl_actual_33_0, nl_actual_33_1, nl_actual_33_2, nl_actual_33_3);
    const nl_type_12 nl_local_12 = nl_call_33;
    if (divisions != 1 || changes != 1) abort();
    printf("staged %u %zu %u %zu\n", (unsigned)nl_local_12.f1, nl_local_12.f0.f0, (unsigned)nl_local_12.f0.f1, nl_local_12.f2);
    (void)nl_local_12;
    const nl_type_10 nl_actual_40_0 = nl_local_1;
    const nl_type_11 nl_actual_40_1 = nl_local_2;
    const _Bool nl_actual_40_2 = nl_local_5;
    const size_t nl_actual_40_3 = ((size_t)UINTMAX_C(42));
    const nl_type_12 nl_call_40 = nl_fn_11(nl_actual_40_0, nl_actual_40_1, nl_actual_40_2, nl_actual_40_3);
    const nl_type_12 nl_local_19 = nl_call_40;
    if (divisions != 1 || changes != 1) abort();
    printf("busy %u %zu %u %zu\n", (unsigned)nl_local_19.f1, nl_local_19.f0.f0, (unsigned)nl_local_19.f0.f1, nl_local_19.f2);
    (void)nl_local_19;
    const nl_type_10 nl_actual_47_0 = nl_local_1;
    const nl_type_11 nl_actual_47_1 = nl_local_3;
    const _Bool nl_actual_47_2 = nl_local_4;
    const size_t nl_actual_47_3 = ((size_t)UINTMAX_C(43));
    const nl_type_12 nl_call_47 = nl_fn_11(nl_actual_47_0, nl_actual_47_1, nl_actual_47_2, nl_actual_47_3);
    const nl_type_12 nl_local_26 = nl_call_47;
    if (divisions != 1 || changes != 1) abort();
    printf("zero %u %zu %u %zu\n", (unsigned)nl_local_26.f1, nl_local_26.f0.f0, (unsigned)nl_local_26.f0.f1, nl_local_26.f2);
    (void)nl_local_26;
    const size_t nl_local_27 = nl_local_1.f0;
    (void)nl_local_27;
    (void)nl_local_12;
    (void)nl_local_19;
    (void)nl_local_26;
    (void)nl_local_27;
    printf("caller %zu %u\n", nl_local_1.f0, (unsigned)nl_local_1.f1);
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
