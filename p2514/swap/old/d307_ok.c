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
typedef struct { int16_t elements[675]; } pk_d307_ok_type_13;
_Static_assert(sizeof(pk_d307_ok_type_13) == 1350 && _Alignof(pk_d307_ok_type_13) == 2, "NewLang Array target layout");
typedef struct { const int16_t *data; size_t length; } pk_d307_ok_read_span_type_11;
typedef struct { int16_t *data; size_t length; } pk_d307_ok_write_span_type_11;
static _Bool pank_past_root(const pk_d307_ok_type_13 *const nl_local_3, const size_t nl_local_4, const uint64_t nl_local_5);

static _Bool pank_past_root(const pk_d307_ok_type_13 *const nl_local_3, const size_t nl_local_4, const uint64_t nl_local_5)
{
    (void)nl_local_3;
    (void)nl_local_4;
    (void)nl_local_5;
    const _Bool nl_binary_4 = nl_local_4 >= ((size_t)UINTMAX_C(668));
    if (nl_binary_4) {
        return ((_Bool)1);
    } else {
    }
    const size_t nl_binary_11 = nl_local_4 + ((size_t)UINTMAX_C(8));
    const size_t nl_local_6 = nl_binary_11;
    (void)nl_local_6;
    const _Bool nl_binary_16 = ((size_t)UINTMAX_C(668)) <= nl_local_6;
    if (nl_binary_16) {
        return ((_Bool)1);
    } else {
    }
    const pk_d307_ok_type_13 *const nl_actual_22_0 = nl_local_3;
    const pk_d307_ok_read_span_type_11 nl_span_22 = { nl_actual_22_0->elements, 675 };
    (void)nl_span_22;
    const pk_d307_ok_read_span_type_11 nl_actual_26_0 = nl_span_22;
    const size_t nl_binary_25 = nl_local_4 + ((size_t)UINTMAX_C(8));
    const size_t nl_actual_26_1 = nl_binary_25;
    const int16_t *const nl_span_26 = nl_actual_26_0.data + nl_actual_26_1;
    (void)nl_span_26;
    const int16_t nl_read_27 = *nl_span_26;
    const int32_t nl_local_7 = (int32_t)nl_read_27;
    (void)nl_local_7;
    const int32_t nl_int_33_0 = nl_local_7;
    const int32_t nl_int_33_1 = nl_local_7;
    const int32_t nl_binary_33 = (int32_t)((intmax_t)nl_int_33_0 * (intmax_t)nl_int_33_1);
    const int32_t nl_local_8 = nl_binary_33;
    (void)nl_local_8;
    const int32_t nl_int_38_0 = nl_local_8;
    const int32_t nl_int_38_1 = ((int32_t)UINTMAX_C(0));
    const _Bool nl_binary_38 = (_Bool)((intmax_t)nl_int_38_0 < (intmax_t)nl_int_38_1);
    if (nl_binary_38) {
        return ((_Bool)0);
    } else {
    }
    const uint64_t nl_int_46_0 = (uint64_t)nl_local_8;
    const uint64_t nl_int_46_1 = nl_local_5;
    const _Bool nl_binary_46 = (_Bool)((uintmax_t)nl_int_46_0 > (uintmax_t)nl_int_46_1);
    return nl_binary_46;
}


