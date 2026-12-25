#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { size_t f0; } pk_c71_ok_type_10;
_Static_assert(sizeof(pk_c71_ok_type_10) == 8 && _Alignof(pk_c71_ok_type_10) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(pk_c71_ok_type_10, f0) == 0, "NewLang nominal field layout");
static size_t pank_adjust_column(pk_c71_ok_type_10 *const nl_local_3, const size_t nl_local_4, const uint8_t nl_local_5, const size_t nl_local_6);

static size_t pank_adjust_column(pk_c71_ok_type_10 *const nl_local_3, const size_t nl_local_4, const uint8_t nl_local_5, const size_t nl_local_6)
{
    (void)nl_local_3;
    (void)nl_local_4;
    (void)nl_local_5;
    (void)nl_local_6;
    const _Bool nl_binary_4 = nl_local_4 > ((size_t)UINTMAX_C(9223372036854775807));
    if (nl_binary_4) {
        return nl_local_4;
    } else {
    }
    const _Bool nl_binary_11 = nl_local_6 > ((size_t)UINTMAX_C(2));
    if (nl_binary_11) {
        return nl_local_4;
    } else {
    }
    const uint8_t nl_int_18_0 = nl_local_5;
    const uint8_t nl_int_18_1 = 8;
    const _Bool nl_binary_18 = (_Bool)((uintmax_t)nl_int_18_0 == (uintmax_t)nl_int_18_1);
    if (nl_binary_18) {
        size_t *const nl_field_ref_3 = &(nl_local_3->f0);
        const size_t nl_read_4 = *nl_field_ref_3;
        const size_t nl_local_7 = nl_read_4;
        (void)nl_local_7;
        const _Bool nl_binary_9 = nl_local_7 < nl_local_4;
        size_t nl_if_value_2_10;
        if (nl_binary_9) {
            const size_t nl_binary_4 = nl_local_4 - nl_local_7;
            nl_if_value_2_10 = nl_binary_4;
        } else {
            nl_if_value_2_10 = ((size_t)UINTMAX_C(0));
        }
        return nl_if_value_2_10;
    } else {
    }
    const uint8_t nl_int_25_0 = nl_local_5;
    const uint8_t nl_int_25_1 = 13;
    const _Bool nl_binary_25 = (_Bool)((uintmax_t)nl_int_25_0 == (uintmax_t)nl_int_25_1);
    if (nl_binary_25) {
        return ((size_t)UINTMAX_C(0));
    } else {
    }
    const uint8_t nl_int_32_0 = nl_local_5;
    const uint8_t nl_int_32_1 = 9;
    const _Bool nl_binary_32 = (_Bool)((uintmax_t)nl_int_32_0 == (uintmax_t)nl_int_32_1);
    if (nl_binary_32) {
        size_t *const nl_field_ref_4 = &(nl_local_3->f0);
        const size_t nl_incoming_2 = ((size_t)UINTMAX_C(1));
        *nl_field_ref_4 = nl_incoming_2;
        const size_t nl_binary_9 = nl_local_4 % ((size_t)UINTMAX_C(8));
        const size_t nl_local_7 = nl_binary_9;
        (void)nl_local_7;
        const size_t nl_binary_14 = ((size_t)UINTMAX_C(8)) - nl_local_7;
        const size_t nl_local_8 = nl_binary_14;
        (void)nl_local_8;
        const size_t nl_binary_19 = nl_local_4 + nl_local_8;
        return nl_binary_19;
    } else {
    }
    size_t *const nl_field_ref_39 = &(nl_local_3->f0);
    const size_t nl_incoming_37 = nl_local_6;
    *nl_field_ref_39 = nl_incoming_37;
    const size_t nl_binary_44 = nl_local_4 + nl_local_6;
    return nl_binary_44;
}


