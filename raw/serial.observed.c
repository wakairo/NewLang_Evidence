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
typedef struct { nl_type_10 f0; uint8_t f1; size_t f2; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 32 && _Alignof(nl_type_11) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 16, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f2) == 24, "NewLang nominal field layout");
static nl_type_11 nl_fn_11(nl_type_10 nl_local_4, const size_t nl_local_5, const _Bool nl_local_6, const size_t nl_local_7);
static void nl_fn_10(void);

static nl_type_11 nl_fn_11(nl_type_10 nl_local_4, const size_t nl_local_5, const _Bool nl_local_6, const size_t nl_local_7)
{
    (void)nl_local_4;
    (void)nl_local_5;
    (void)nl_local_6;
    (void)nl_local_7;
    uint8_t nl_if_value_1_3;
    if (nl_local_6) {
        {
            size_t *const nl_local_8 = &nl_local_4.f0;
            (void)nl_local_8;
            const size_t nl_incoming_4 = nl_local_5;
            const size_t nl_replace_old_4 = *nl_local_8;
            *nl_local_8 = nl_incoming_4;
            printf("change %zu %zu %u\n", nl_replace_old_4, *nl_local_8,
                   (unsigned)(nl_local_8 == &nl_local_4.f0));
            (void)nl_replace_old_4;
        }
        nl_if_value_1_3 = 0;
    } else {
        nl_if_value_1_3 = 1;
        puts("busy arm");
    }
    const uint8_t nl_local_8 = nl_if_value_1_3;
    (void)nl_local_8;
    const nl_type_10 nl_member_8 = nl_local_4;
    const uint8_t nl_member_10 = nl_local_8;
    const size_t nl_member_12 = nl_local_7;
    const nl_type_11 nl_product_6 = { .f0 = nl_member_8, .f1 = nl_member_10, .f2 = nl_member_12, };
    return nl_product_6;
}

static void nl_fn_10(void)
{
    const size_t nl_member_4 = ((size_t)UINTMAX_C(625));
    const uint8_t nl_member_6 = 2;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    const nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const _Bool nl_binary_11 = ((size_t)UINTMAX_C(0)) < ((size_t)UINTMAX_C(1));
    const _Bool nl_local_2 = nl_binary_11;
    (void)nl_local_2;
    const _Bool nl_binary_16 = ((size_t)UINTMAX_C(1)) < ((size_t)UINTMAX_C(0));
    const _Bool nl_local_3 = nl_binary_16;
    (void)nl_local_3;
    const nl_type_10 nl_actual_19_0 = nl_local_1;
    const size_t nl_actual_19_1 = ((size_t)UINTMAX_C(312));
    const _Bool nl_actual_19_2 = nl_local_2;
    const size_t nl_actual_19_3 = ((size_t)UINTMAX_C(41));
    const nl_type_11 nl_call_19 = nl_fn_11(nl_actual_19_0, nl_actual_19_1, nl_actual_19_2, nl_actual_19_3);
    const nl_type_11 nl_local_9 = nl_call_19;
    (void)nl_local_9;
    const nl_type_10 nl_actual_26_0 = nl_local_1;
    const size_t nl_actual_26_1 = ((size_t)UINTMAX_C(208));
    const _Bool nl_actual_26_2 = nl_local_3;
    const size_t nl_actual_26_3 = ((size_t)UINTMAX_C(42));
    const nl_type_11 nl_call_26 = nl_fn_11(nl_actual_26_0, nl_actual_26_1, nl_actual_26_2, nl_actual_26_3);
    const nl_type_11 nl_local_15 = nl_call_26;
    (void)nl_local_15;
    const nl_type_11 nl_pattern_34 = nl_local_9;
    const nl_type_10 nl_local_16 = nl_pattern_34.f0;
    (void)nl_local_16;
    const uint8_t nl_local_17 = nl_pattern_34.f1;
    (void)nl_local_17;
    const size_t nl_local_18 = nl_pattern_34.f2;
    (void)nl_local_18;
    const size_t nl_local_19 = nl_local_16.f0;
    (void)nl_local_19;
    const uint8_t nl_local_20 = nl_local_16.f1;
    (void)nl_local_20;
    (void)nl_local_19;
    (void)nl_local_20;
    (void)nl_local_17;
    (void)nl_local_18;
    const size_t nl_local_21 = nl_local_1.f0;
    (void)nl_local_21;
    const uint8_t nl_local_22 = nl_local_1.f1;
    (void)nl_local_22;
    (void)nl_local_21;
    (void)nl_local_22;
    (void)nl_local_15;
    printf("staged %u %zu %u %zu\n", (unsigned)nl_local_9.f1, nl_local_9.f0.f0,
           (unsigned)nl_local_9.f0.f1, nl_local_9.f2);
    printf("busy %u %zu %u %zu\n", (unsigned)nl_local_15.f1, nl_local_15.f0.f0,
           (unsigned)nl_local_15.f0.f1, nl_local_15.f2);
    printf("caller %zu %u\n", nl_local_21, (unsigned)nl_local_22);
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
