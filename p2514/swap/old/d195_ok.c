#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { uint8_t elements[2]; } pk_d195_ok_type_12;
_Static_assert(sizeof(pk_d195_ok_type_12) == 2 && _Alignof(pk_d195_ok_type_12) == 1, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } pk_d195_ok_read_span_type_6;
typedef struct { uint8_t *data; size_t length; } pk_d195_ok_write_span_type_6;
typedef struct { uint8_t tag; union { pk_d195_ok_read_span_type_6 some; }; } pk_d195_ok_type_11;
_Static_assert(sizeof(pk_d195_ok_type_11) == 24 && _Alignof(pk_d195_ok_type_11) == 8 && offsetof(pk_d195_ok_type_11, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(pk_d195_ok_type_11, some) == 8 && sizeof(pk_d195_ok_read_span_type_6) == 16 && _Alignof(pk_d195_ok_read_span_type_6) == 8, "NewLang payload target layout");
static size_t pank_store_in(const pk_d195_ok_read_span_type_6 nl_local_5);
static _Bool pank_reply(const pk_d195_ok_type_11 nl_local_3);

static size_t pank_store_in(const pk_d195_ok_read_span_type_6 nl_local_5)
{
    (void)nl_local_5;
    const pk_d195_ok_read_span_type_6 nl_actual_3_0 = nl_local_5;
    const size_t nl_span_length_3 = nl_actual_3_0.length;
    return nl_span_length_3;
}

static _Bool pank_reply(const pk_d195_ok_type_11 nl_local_3)
{
    (void)nl_local_3;
    const pk_d195_ok_type_11 nl_matched_1_3 = nl_local_3;
    switch (nl_matched_1_3.tag) {
    case 1: {
        return ((_Bool)0);
    }
    case 2: {
        const pk_d195_ok_read_span_type_6 nl_local_4 = nl_matched_1_3.some;
        (void)nl_local_4;
        const pk_d195_ok_read_span_type_6 nl_actual_2_0 = nl_local_4;
        const size_t nl_call_2 = pank_store_in(nl_actual_2_0);
        (void)nl_call_2;
        break;
    }
    default: abort();
    }
    return ((_Bool)1);
}


