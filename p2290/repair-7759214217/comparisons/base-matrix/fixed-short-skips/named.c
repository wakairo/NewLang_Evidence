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
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    const size_t nl_member_4 = ((size_t)UINTMAX_C(0));
    const uint8_t nl_member_6 = 1;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(256));
    (void)nl_local_2;
    {
        uint8_t *const nl_local_3 = &nl_local_1.f1;
        (void)nl_local_3;
        const _Bool nl_binary_16 = nl_local_2 <= ((size_t)UINTMAX_C(255));
        _Bool nl_if_value_2_17;
        if (nl_binary_16) {
            const uint8_t nl_int_5_0 = (uint8_t)nl_local_2;
            const uint8_t nl_int_5_1 = 42;
            const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 == (uintmax_t)nl_int_5_1);
            nl_if_value_2_17 = nl_binary_5;
        } else {
            nl_if_value_2_17 = 0;
        }
        uint8_t nl_if_value_2_18;
        if (nl_if_value_2_17) {
            nl_if_value_2_18 = 42;
        } else {
            nl_if_value_2_18 = 3;
        }
        const uint8_t nl_local_4 = nl_if_value_2_18;
        (void)nl_local_4;
        const uint8_t nl_incoming_21 = nl_local_4;
        const uint8_t nl_replace_old_21 = *nl_local_3;
        *nl_local_3 = nl_incoming_21;
        (void)nl_replace_old_21;
    }
    const uint8_t nl_local_5 = nl_local_1.f1;
    (void)nl_local_5;
    (void)nl_local_5;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
