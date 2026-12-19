#include <stddef.h>
static size_t review_phases, review_reads;
static const size_t review_expected[] = { 0, 1, 2, 3 };
#include <stdlib.h>
static unsigned seen_changes, seen_exits;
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
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 38;
    const uint8_t nl_member_6 = 227;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    const nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(0));
    (void)nl_local_2;
    const size_t nl_local_3 = nl_local_2;
    (void)nl_local_3;
    size_t nl_loop_value_16;
    size_t nl_loop_carry_16 = nl_local_3;
    for (;;) {
        const size_t nl_local_4 = nl_loop_carry_16;
        if (review_phases >= 4 || nl_local_4 != review_expected[review_phases]) abort();
        ++review_phases;
        (void)nl_local_4;
        const _Bool nl_binary_4 = nl_local_4 < ((size_t)UINTMAX_C(3));
        if (nl_binary_4) {
            const uint8_t nl_local_5 = nl_local_1.f0;
            if (nl_local_5 != 38) abort();
            ++review_reads;
            (void)nl_local_5;
            const uint8_t nl_local_6 = nl_local_1.f1;
            if (nl_local_6 != 227) abort();
            ++review_reads;
            (void)nl_local_6;
            (void)nl_local_5;
            (void)nl_local_6;
            const size_t nl_int_14_0 = nl_local_4;
            const size_t nl_int_14_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_14 = (size_t)((uintmax_t)nl_int_14_0 + (uintmax_t)nl_int_14_1);
            const size_t nl_loop_next_15_0 = nl_binary_14;
            nl_loop_carry_16 = nl_loop_next_15_0;
            continue;
        } else {
            nl_loop_value_16 = nl_local_4;
            break;
        }
    }
    const size_t nl_local_4 = nl_loop_value_16;
    (void)nl_local_4;
    const uint8_t nl_local_5 = nl_local_1.f0;
    (void)nl_local_5;
    const uint8_t nl_local_6 = nl_local_1.f1;
    (void)nl_local_6;
    const size_t nl_local_7 = nl_local_4;
    (void)nl_local_7;
    if (nl_local_4 != 3) abort();
    if (nl_local_7 != 3) abort();
    if (nl_local_1.f0 != 38) abort();
    if (nl_local_1.f1 != 227) abort();
    if (nl_local_5 != 38) abort();
    if (nl_local_6 != 227) abort();
    return;
}

int main(void)
{
    nl_fn_10();
    if (review_phases != 4 || review_reads != 6) abort();
    if (seen_changes != 0 || seen_exits != 0) abort();
    return 0;
}
