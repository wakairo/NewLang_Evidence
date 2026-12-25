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
typedef struct { size_t f0; size_t f1; } pk_d187_ok_check_type_12;
_Static_assert(sizeof(pk_d187_ok_check_type_12) == 16 && _Alignof(pk_d187_ok_check_type_12) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(pk_d187_ok_check_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(pk_d187_ok_check_type_12, f1) == 8, "NewLang nominal field layout");
typedef struct { uint8_t elements[1]; } pk_d187_ok_check_type_10;
_Static_assert(sizeof(pk_d187_ok_check_type_10) == 1 && _Alignof(pk_d187_ok_check_type_10) == 1, "NewLang Array target layout");
typedef struct { uint8_t elements[4]; } pk_d187_ok_check_type_11;
_Static_assert(sizeof(pk_d187_ok_check_type_11) == 4 && _Alignof(pk_d187_ok_check_type_11) == 1, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } pk_d187_ok_check_read_span_type_6;
typedef struct { uint8_t *data; size_t length; } pk_d187_ok_check_write_span_type_6;
static uint8_t pank_blank(pk_d187_ok_check_type_12 *const nl_local_7, const pk_d187_ok_check_write_span_type_6 nl_local_8, const pk_d187_ok_check_read_span_type_6 nl_local_9, const size_t nl_local_10, const size_t nl_local_11, const _Bool nl_local_12);

static uint8_t pank_blank(pk_d187_ok_check_type_12 *const nl_local_7, const pk_d187_ok_check_write_span_type_6 nl_local_8, const pk_d187_ok_check_read_span_type_6 nl_local_9, const size_t nl_local_10, const size_t nl_local_11, const _Bool nl_local_12)
{
    (void)nl_local_7;
    (void)nl_local_8;
    (void)nl_local_9;
    (void)nl_local_10;
    (void)nl_local_11;
    (void)nl_local_12;
    size_t *const nl_field_ref_3 = &(nl_local_7->f1);
    const size_t nl_read_4 = *nl_field_ref_3;
    const size_t nl_local_13 = nl_read_4;
    (void)nl_local_13;
    const _Bool nl_binary_9 = nl_local_13 > ((size_t)UINTMAX_C(9223372036854775807));
    if (nl_binary_9) {
        return 2;
    } else {
    }
    const _Bool nl_binary_16 = nl_local_10 > ((size_t)UINTMAX_C(2));
    if (nl_binary_16) {
        return 2;
    } else {
    }
    const size_t nl_binary_23 = nl_local_13 + nl_local_10;
    const size_t nl_local_14 = nl_binary_23;
    (void)nl_local_14;
    size_t *const nl_field_ref_28 = &(nl_local_7->f1);
    const size_t nl_incoming_26 = nl_local_14;
    *nl_field_ref_28 = nl_incoming_26;
    if (nl_local_12) {
        const _Bool nl_binary_4 = nl_local_14 >= nl_local_11;
        if (nl_binary_4) {
            return 1;
        } else {
        }
    } else {
    }
    size_t *const nl_field_ref_35 = &(nl_local_7->f0);
    const size_t nl_read_36 = *nl_field_ref_35;
    const size_t nl_local_15 = nl_read_36;
    (void)nl_local_15;
    const size_t nl_int_42_0 = nl_local_15;
    const pk_d187_ok_check_write_span_type_6 nl_actual_41_0 = nl_local_8;
    const size_t nl_span_length_41 = nl_actual_41_0.length;
    const size_t nl_int_42_1 = nl_span_length_41;
    const _Bool nl_binary_42 = (_Bool)((uintmax_t)nl_int_42_0 > (uintmax_t)nl_int_42_1);
    if (nl_binary_42) {
        return 3;
    } else {
    }
    const pk_d187_ok_check_write_span_type_6 nl_actual_48_0 = nl_local_8;
    const size_t nl_span_length_48 = nl_actual_48_0.length;
    const size_t nl_int_50_0 = nl_span_length_48;
    const size_t nl_int_50_1 = nl_local_15;
    const size_t nl_binary_50 = (size_t)((uintmax_t)nl_int_50_0 - (uintmax_t)nl_int_50_1);
    const size_t nl_local_16 = nl_binary_50;
    (void)nl_local_16;
    const pk_d187_ok_check_read_span_type_6 nl_actual_54_0 = nl_local_9;
    const size_t nl_span_length_54 = nl_actual_54_0.length;
    const size_t nl_int_56_0 = nl_span_length_54;
    const size_t nl_int_56_1 = nl_local_16;
    const _Bool nl_binary_56 = (_Bool)((uintmax_t)nl_int_56_0 > (uintmax_t)nl_int_56_1);
    if (nl_binary_56) {
        return 3;
    } else {
    }
    const size_t nl_int_64_0 = nl_local_15;
    const pk_d187_ok_check_read_span_type_6 nl_actual_63_0 = nl_local_9;
    const size_t nl_span_length_63 = nl_actual_63_0.length;
    const size_t nl_int_64_1 = nl_span_length_63;
    const size_t nl_binary_64 = (size_t)((uintmax_t)nl_int_64_0 + (uintmax_t)nl_int_64_1);
    const size_t nl_local_17 = nl_binary_64;
    (void)nl_local_17;
    const pk_d187_ok_check_write_span_type_6 nl_actual_71_0 = nl_local_8;
    const size_t nl_actual_71_1 = nl_local_15;
    const pk_d187_ok_check_read_span_type_6 nl_actual_70_0 = nl_local_9;
    const size_t nl_span_length_70 = nl_actual_70_0.length;
    const size_t nl_actual_71_2 = nl_span_length_70;
    const pk_d187_ok_check_write_span_type_6 nl_span_71 = { nl_actual_71_2 ? nl_actual_71_0.data + nl_actual_71_1 : NULL, nl_actual_71_2 };
    (void)nl_span_71;
    const pk_d187_ok_check_write_span_type_6 nl_local_18 = nl_span_71;
    (void)nl_local_18;
    size_t nl_loop_carry_75 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_19 = nl_loop_carry_75;
        (void)nl_local_19;
        const size_t nl_int_5_0 = nl_local_19;
        const pk_d187_ok_check_read_span_type_6 nl_actual_4_0 = nl_local_9;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
        if (nl_binary_5) {
            const size_t nl_int_5_0 = nl_local_19;
            const pk_d187_ok_check_write_span_type_6 nl_actual_4_0 = nl_local_18;
            const size_t nl_span_length_4 = nl_actual_4_0.length;
            const size_t nl_int_5_1 = nl_span_length_4;
            const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
            if (nl_binary_5) {
                const pk_d187_ok_check_write_span_type_6 nl_actual_5_0 = nl_local_18;
                const size_t nl_actual_5_1 = nl_local_19;
                uint8_t *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
                (void)nl_span_5;
                const pk_d187_ok_check_read_span_type_6 nl_actual_8_0 = nl_local_9;
                const size_t nl_actual_8_1 = nl_local_19;
                const uint8_t *const nl_span_8 = nl_actual_8_0.data + nl_actual_8_1;
                (void)nl_span_8;
                const uint8_t nl_read_9 = *nl_span_8;
                const uint8_t nl_incoming_2 = nl_read_9;
                *nl_span_5 = nl_incoming_2;
                const size_t nl_int_13_0 = nl_local_19;
                const size_t nl_int_13_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_13 = (size_t)((uintmax_t)nl_int_13_0 + (uintmax_t)nl_int_13_1);
                const size_t nl_loop_next_14_0 = nl_binary_13;
                nl_loop_carry_75 = nl_loop_next_14_0;
                continue;
            } else {
                break;
            }
        } else {
            break;
        }
    }
    size_t *const nl_field_ref_79 = &(nl_local_7->f0);
    const size_t nl_incoming_77 = nl_local_17;
    *nl_field_ref_79 = nl_incoming_77;
    return 0;
}


