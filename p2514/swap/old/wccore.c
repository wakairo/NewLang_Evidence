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
_Static_assert(sizeof(_Bool) == 1 && _Alignof(_Bool) == 1, "NewLang bool target layout");
typedef struct { _Bool f0; _Bool f1; } pk_wccore_type_12;
_Static_assert(sizeof(pk_wccore_type_12) == 2 && _Alignof(pk_wccore_type_12) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(pk_wccore_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(pk_wccore_type_12, f1) == 1, "NewLang nominal field layout");
typedef struct { _Bool elements[256]; } pk_wccore_type_11;
_Static_assert(sizeof(pk_wccore_type_11) == 256 && _Alignof(pk_wccore_type_11) == 1, "NewLang Array target layout");
typedef struct { const _Bool *data; size_t length; } pk_wccore_read_span_type_9;
typedef struct { _Bool *data; size_t length; } pk_wccore_write_span_type_9;
static _Bool pank_byte_class(const pk_wccore_type_11 *const nl_local_5, const pk_wccore_type_11 *const nl_local_6, const uint32_t nl_local_7, const _Bool nl_local_8, pk_wccore_type_12 *const nl_local_9);

static _Bool pank_byte_class(const pk_wccore_type_11 *const nl_local_5, const pk_wccore_type_11 *const nl_local_6, const uint32_t nl_local_7, const _Bool nl_local_8, pk_wccore_type_12 *const nl_local_9)
{
    (void)nl_local_5;
    (void)nl_local_6;
    (void)nl_local_7;
    (void)nl_local_8;
    (void)nl_local_9;
    _Bool nl_if_value_1_3;
    if (nl_local_8) {
        const uint32_t nl_int_4_0 = nl_local_7;
        const uint32_t nl_int_4_1 = ((uint32_t)UINTMAX_C(255));
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 <= (uintmax_t)nl_int_4_1);
        _Bool nl_if_value_2_5;
        if (nl_binary_4) {
            const size_t nl_local_10 = (size_t)nl_local_7;
            (void)nl_local_10;
            _Bool *const nl_field_ref_8 = &(nl_local_9->f0);
            const pk_wccore_type_11 *const nl_actual_10_0 = nl_local_5;
            const pk_wccore_read_span_type_9 nl_span_10 = { nl_actual_10_0->elements, 256 };
            (void)nl_span_10;
            const pk_wccore_read_span_type_9 nl_actual_12_0 = nl_span_10;
            const size_t nl_actual_12_1 = nl_local_10;
            const _Bool *const nl_span_12 = nl_actual_12_0.data + nl_actual_12_1;
            (void)nl_span_12;
            const _Bool nl_read_13 = *nl_span_12;
            const _Bool nl_incoming_6 = nl_read_13;
            *nl_field_ref_8 = nl_incoming_6;
            const pk_wccore_type_11 *const nl_actual_16_0 = nl_local_6;
            const pk_wccore_read_span_type_9 nl_span_16 = { nl_actual_16_0->elements, 256 };
            (void)nl_span_16;
            const pk_wccore_read_span_type_9 nl_actual_18_0 = nl_span_16;
            const size_t nl_actual_18_1 = nl_local_10;
            const _Bool *const nl_span_18 = nl_actual_18_0.data + nl_actual_18_1;
            (void)nl_span_18;
            const _Bool nl_read_19 = *nl_span_18;
            const _Bool nl_local_11 = nl_read_19;
            (void)nl_local_11;
            _Bool *const nl_field_ref_24 = &(nl_local_9->f1);
            _Bool nl_if_value_3_26;
            if (nl_local_11) {
                nl_if_value_3_26 = ((_Bool)0);
            } else {
                nl_if_value_3_26 = ((_Bool)1);
            }
            const _Bool nl_incoming_22 = nl_if_value_3_26;
            *nl_field_ref_24 = nl_incoming_22;
            nl_if_value_2_5 = ((_Bool)1);
        } else {
            nl_if_value_2_5 = ((_Bool)0);
        }
        nl_if_value_1_3 = nl_if_value_2_5;
    } else {
        nl_if_value_1_3 = ((_Bool)0);
    }
    return nl_if_value_1_3;
}


