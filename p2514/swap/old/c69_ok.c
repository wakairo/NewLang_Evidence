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
typedef struct { uint8_t tag; union { size_t some; }; } pk_c69_ok_type_13;
_Static_assert(sizeof(pk_c69_ok_type_13) == 16 && _Alignof(pk_c69_ok_type_13) == 8 && offsetof(pk_c69_ok_type_13, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(pk_c69_ok_type_13, some) == 8 && sizeof(size_t) == 8 && _Alignof(size_t) == 8, "NewLang payload target layout");
typedef struct { uint8_t elements[2]; } pk_c69_ok_type_12;
_Static_assert(sizeof(pk_c69_ok_type_12) == 2 && _Alignof(pk_c69_ok_type_12) == 1, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } pk_c69_ok_read_span_type_6;
typedef struct { uint8_t *data; size_t length; } pk_c69_ok_write_span_type_6;
typedef struct { uint8_t tag; union { pk_c69_ok_read_span_type_6 some; }; } pk_c69_ok_type_11;
_Static_assert(sizeof(pk_c69_ok_type_11) == 24 && _Alignof(pk_c69_ok_type_11) == 8 && offsetof(pk_c69_ok_type_11, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(pk_c69_ok_type_11, some) == 8 && sizeof(pk_c69_ok_read_span_type_6) == 16 && _Alignof(pk_c69_ok_read_span_type_6) == 8, "NewLang payload target layout");
static _Bool pank_starts_no(const pk_c69_ok_read_span_type_6 nl_local_8);
static uint8_t pank_lower(const uint8_t nl_local_21);
static _Bool pank_item_is(const pk_c69_ok_read_span_type_6 nl_local_16, const pk_c69_ok_read_span_type_6 nl_local_17);
static uint8_t pank_item_at(const pk_c69_ok_read_span_type_6 nl_local_12, const size_t nl_local_13, const pk_c69_ok_read_span_type_6 nl_local_14);
static pk_c69_ok_type_13 pank_next_item(const pk_c69_ok_read_span_type_6 nl_local_21, const size_t nl_local_22);
static _Bool pank_in_list(const pk_c69_ok_read_span_type_6 nl_local_6, const pk_c69_ok_read_span_type_6 nl_local_7);
static _Bool pank_match_fstype(const pk_c69_ok_type_11 nl_local_3, const pk_c69_ok_type_11 nl_local_4);

static _Bool pank_starts_no(const pk_c69_ok_read_span_type_6 nl_local_8)
{
    (void)nl_local_8;
    const pk_c69_ok_read_span_type_6 nl_actual_3_0 = nl_local_8;
    const size_t nl_span_length_3 = nl_actual_3_0.length;
    const size_t nl_int_5_0 = nl_span_length_3;
    const size_t nl_int_5_1 = ((size_t)UINTMAX_C(2));
    const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 >= (uintmax_t)nl_int_5_1);
    _Bool nl_if_value_1_6;
    if (nl_binary_5) {
        const pk_c69_ok_read_span_type_6 nl_actual_4_0 = nl_local_8;
        const size_t nl_actual_4_1 = ((size_t)UINTMAX_C(0));
        const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
        (void)nl_span_4;
        const uint8_t nl_read_5 = *nl_span_4;
        const uint8_t nl_int_7_0 = nl_read_5;
        const uint8_t nl_int_7_1 = 110;
        const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 == (uintmax_t)nl_int_7_1);
        _Bool nl_if_value_2_8;
        if (nl_binary_7) {
            const pk_c69_ok_read_span_type_6 nl_actual_4_0 = nl_local_8;
            const size_t nl_actual_4_1 = ((size_t)UINTMAX_C(1));
            const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
            (void)nl_span_4;
            const uint8_t nl_read_5 = *nl_span_4;
            const uint8_t nl_int_7_0 = nl_read_5;
            const uint8_t nl_int_7_1 = 111;
            const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 == (uintmax_t)nl_int_7_1);
            nl_if_value_2_8 = nl_binary_7;
        } else {
            nl_if_value_2_8 = ((_Bool)0);
        }
        nl_if_value_1_6 = nl_if_value_2_8;
    } else {
        nl_if_value_1_6 = ((_Bool)0);
    }
    return nl_if_value_1_6;
}

static uint8_t pank_lower(const uint8_t nl_local_21)
{
    (void)nl_local_21;
    const uint8_t nl_int_4_0 = nl_local_21;
    const uint8_t nl_int_4_1 = 65;
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 >= (uintmax_t)nl_int_4_1);
    uint8_t nl_if_value_1_5;
    if (nl_binary_4) {
        const uint8_t nl_int_4_0 = nl_local_21;
        const uint8_t nl_int_4_1 = 90;
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 <= (uintmax_t)nl_int_4_1);
        uint8_t nl_if_value_2_5;
        if (nl_binary_4) {
            const uint8_t nl_int_4_0 = nl_local_21;
            const uint8_t nl_int_4_1 = 32;
            const uint8_t nl_binary_4 = (uint8_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
            nl_if_value_2_5 = nl_binary_4;
        } else {
            nl_if_value_2_5 = nl_local_21;
        }
        nl_if_value_1_5 = nl_if_value_2_5;
    } else {
        nl_if_value_1_5 = nl_local_21;
    }
    return nl_if_value_1_5;
}

static _Bool pank_item_is(const pk_c69_ok_read_span_type_6 nl_local_16, const pk_c69_ok_read_span_type_6 nl_local_17)
{
    (void)nl_local_16;
    (void)nl_local_17;
    size_t nl_loop_carry_3 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_18 = nl_loop_carry_3;
        (void)nl_local_18;
        const size_t nl_int_5_0 = nl_local_18;
        const pk_c69_ok_read_span_type_6 nl_actual_4_0 = nl_local_16;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
        if (nl_binary_5) {
            const pk_c69_ok_read_span_type_6 nl_actual_4_0 = nl_local_16;
            const size_t nl_actual_4_1 = nl_local_18;
            const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
            (void)nl_span_4;
            const uint8_t nl_read_5 = *nl_span_4;
            const uint8_t nl_local_19 = nl_read_5;
            (void)nl_local_19;
            const size_t nl_int_11_0 = nl_local_18;
            const pk_c69_ok_read_span_type_6 nl_actual_10_0 = nl_local_17;
            const size_t nl_span_length_10 = nl_actual_10_0.length;
            const size_t nl_int_11_1 = nl_span_length_10;
            const _Bool nl_binary_11 = (_Bool)((uintmax_t)nl_int_11_0 < (uintmax_t)nl_int_11_1);
            if (nl_binary_11) {
                const pk_c69_ok_read_span_type_6 nl_actual_4_0 = nl_local_17;
                const size_t nl_actual_4_1 = nl_local_18;
                const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
                (void)nl_span_4;
                const uint8_t nl_read_5 = *nl_span_4;
                const uint8_t nl_local_20 = nl_read_5;
                (void)nl_local_20;
                const uint8_t nl_actual_8_0 = nl_local_19;
                const uint8_t nl_call_8 = pank_lower(nl_actual_8_0);
                const uint8_t nl_int_12_0 = nl_call_8;
                const uint8_t nl_actual_10_0 = nl_local_20;
                const uint8_t nl_call_10 = pank_lower(nl_actual_10_0);
                const uint8_t nl_int_12_1 = nl_call_10;
                const _Bool nl_binary_12 = (_Bool)((uintmax_t)nl_int_12_0 == (uintmax_t)nl_int_12_1);
                if (nl_binary_12) {
                    const size_t nl_int_4_0 = nl_local_18;
                    const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                    const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                    const size_t nl_loop_next_5_0 = nl_binary_4;
                    nl_loop_carry_3 = nl_loop_next_5_0;
                    continue;
                } else {
                    return ((_Bool)0);
                }
            } else {
                const uint8_t nl_int_4_0 = nl_local_19;
                const uint8_t nl_int_4_1 = 44;
                const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
                return nl_binary_4;
            }
        } else {
            const size_t nl_int_5_0 = nl_local_18;
            const pk_c69_ok_read_span_type_6 nl_actual_4_0 = nl_local_17;
            const size_t nl_span_length_4 = nl_actual_4_0.length;
            const size_t nl_int_5_1 = nl_span_length_4;
            const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 == (uintmax_t)nl_int_5_1);
            return nl_binary_5;
        }
    }
}

static uint8_t pank_item_at(const pk_c69_ok_read_span_type_6 nl_local_12, const size_t nl_local_13, const pk_c69_ok_read_span_type_6 nl_local_14)
{
    (void)nl_local_12;
    (void)nl_local_13;
    (void)nl_local_14;
    const size_t nl_int_5_0 = nl_local_13;
    const pk_c69_ok_read_span_type_6 nl_actual_4_0 = nl_local_12;
    const size_t nl_span_length_4 = nl_actual_4_0.length;
    const size_t nl_int_5_1 = nl_span_length_4;
    const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 > (uintmax_t)nl_int_5_1);
    if (nl_binary_5) {
        return 0;
    } else {
    }
    const pk_c69_ok_read_span_type_6 nl_actual_16_0 = nl_local_12;
    const size_t nl_actual_16_1 = nl_local_13;
    const pk_c69_ok_read_span_type_6 nl_actual_13_0 = nl_local_12;
    const size_t nl_span_length_13 = nl_actual_13_0.length;
    const size_t nl_int_15_0 = nl_span_length_13;
    const size_t nl_int_15_1 = nl_local_13;
    const size_t nl_binary_15 = (size_t)((uintmax_t)nl_int_15_0 - (uintmax_t)nl_int_15_1);
    const size_t nl_actual_16_2 = nl_binary_15;
    const pk_c69_ok_read_span_type_6 nl_span_16 = { nl_actual_16_2 ? nl_actual_16_0.data + nl_actual_16_1 : NULL, nl_actual_16_2 };
    (void)nl_span_16;
    const pk_c69_ok_read_span_type_6 nl_local_15 = nl_span_16;
    (void)nl_local_15;
    const pk_c69_ok_read_span_type_6 nl_actual_19_0 = nl_local_15;
    const pk_c69_ok_read_span_type_6 nl_actual_19_1 = nl_local_14;
    const _Bool nl_call_19 = pank_item_is(nl_actual_19_0, nl_actual_19_1);
    if (nl_call_19) {
        return 1;
    } else {
    }
    const pk_c69_ok_read_span_type_6 nl_actual_27_0 = nl_local_15;
    const size_t nl_span_length_27 = nl_actual_27_0.length;
    const size_t nl_int_29_0 = nl_span_length_27;
    const size_t nl_int_29_1 = ((size_t)UINTMAX_C(2));
    const _Bool nl_binary_29 = (_Bool)((uintmax_t)nl_int_29_0 < (uintmax_t)nl_int_29_1);
    if (nl_binary_29) {
        return 0;
    } else {
    }
    const pk_c69_ok_read_span_type_6 nl_actual_40_0 = nl_local_15;
    const size_t nl_actual_40_1 = ((size_t)UINTMAX_C(2));
    const pk_c69_ok_read_span_type_6 nl_actual_37_0 = nl_local_15;
    const size_t nl_span_length_37 = nl_actual_37_0.length;
    const size_t nl_int_39_0 = nl_span_length_37;
    const size_t nl_int_39_1 = ((size_t)UINTMAX_C(2));
    const size_t nl_binary_39 = (size_t)((uintmax_t)nl_int_39_0 - (uintmax_t)nl_int_39_1);
    const size_t nl_actual_40_2 = nl_binary_39;
    const pk_c69_ok_read_span_type_6 nl_span_40 = { nl_actual_40_2 ? nl_actual_40_0.data + nl_actual_40_1 : NULL, nl_actual_40_2 };
    (void)nl_span_40;
    const pk_c69_ok_read_span_type_6 nl_local_18 = nl_span_40;
    (void)nl_local_18;
    const pk_c69_ok_read_span_type_6 nl_actual_43_0 = nl_local_15;
    const _Bool nl_call_43 = pank_starts_no(nl_actual_43_0);
    uint8_t nl_if_value_1_45;
    if (nl_call_43) {
        const pk_c69_ok_read_span_type_6 nl_actual_2_0 = nl_local_18;
        const pk_c69_ok_read_span_type_6 nl_actual_2_1 = nl_local_14;
        const _Bool nl_call_2 = pank_item_is(nl_actual_2_0, nl_actual_2_1);
        uint8_t nl_if_value_2_5;
        if (nl_call_2) {
            nl_if_value_2_5 = 2;
        } else {
            nl_if_value_2_5 = 0;
        }
        nl_if_value_1_45 = nl_if_value_2_5;
    } else {
        nl_if_value_1_45 = 0;
    }
    return nl_if_value_1_45;
}

static pk_c69_ok_type_13 pank_next_item(const pk_c69_ok_read_span_type_6 nl_local_21, const size_t nl_local_22)
{
    (void)nl_local_21;
    (void)nl_local_22;
    pk_c69_ok_type_13 nl_loop_value_3;
    size_t nl_loop_carry_3 = nl_local_22;
    for (;;) {
        const size_t nl_local_23 = nl_loop_carry_3;
        (void)nl_local_23;
        const size_t nl_int_5_0 = nl_local_23;
        const pk_c69_ok_read_span_type_6 nl_actual_4_0 = nl_local_21;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
        if (nl_binary_5) {
            const pk_c69_ok_read_span_type_6 nl_actual_4_0 = nl_local_21;
            const size_t nl_actual_4_1 = nl_local_23;
            const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
            (void)nl_span_4;
            const uint8_t nl_read_5 = *nl_span_4;
            const uint8_t nl_int_7_0 = nl_read_5;
            const uint8_t nl_int_7_1 = 44;
            const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 == (uintmax_t)nl_int_7_1);
            if (nl_binary_7) {
                const size_t nl_int_4_0 = nl_local_23;
                const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                pk_c69_ok_type_13 nl_result_5 = {.tag = 2, .some = nl_binary_4};
                nl_loop_value_3 = nl_result_5;
                break;
            } else {
                const size_t nl_int_4_0 = nl_local_23;
                const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                const size_t nl_loop_next_5_0 = nl_binary_4;
                nl_loop_carry_3 = nl_loop_next_5_0;
                continue;
            }
        } else {
            pk_c69_ok_type_13 nl_result_2 = {.tag = 1};
            nl_loop_value_3 = nl_result_2;
            break;
        }
    }
    return nl_loop_value_3;
}

static _Bool pank_in_list(const pk_c69_ok_read_span_type_6 nl_local_6, const pk_c69_ok_read_span_type_6 nl_local_7)
{
    (void)nl_local_6;
    (void)nl_local_7;
    const pk_c69_ok_read_span_type_6 nl_actual_2_0 = nl_local_7;
    const _Bool nl_call_2 = pank_starts_no(nl_actual_2_0);
    const _Bool nl_local_9 = nl_call_2;
    (void)nl_local_9;
    size_t nl_if_value_1_7;
    if (nl_local_9) {
        nl_if_value_1_7 = ((size_t)UINTMAX_C(2));
    } else {
        nl_if_value_1_7 = ((size_t)UINTMAX_C(0));
    }
    const size_t nl_local_10 = nl_if_value_1_7;
    (void)nl_local_10;
    size_t nl_loop_carry_11 = nl_local_10;
    for (;;) {
        const size_t nl_local_11 = nl_loop_carry_11;
        (void)nl_local_11;
        const pk_c69_ok_read_span_type_6 nl_actual_2_0 = nl_local_7;
        const size_t nl_actual_2_1 = nl_local_11;
        const pk_c69_ok_read_span_type_6 nl_actual_2_2 = nl_local_6;
        const uint8_t nl_call_2 = pank_item_at(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2);
        const uint8_t nl_local_20 = nl_call_2;
        (void)nl_local_20;
        const uint8_t nl_int_10_0 = nl_local_20;
        const uint8_t nl_int_10_1 = 2;
        const _Bool nl_binary_10 = (_Bool)((uintmax_t)nl_int_10_0 == (uintmax_t)nl_int_10_1);
        if (nl_binary_10) {
            return ((_Bool)0);
        } else {
        }
        const uint8_t nl_int_17_0 = nl_local_20;
        const uint8_t nl_int_17_1 = 1;
        const _Bool nl_binary_17 = (_Bool)((uintmax_t)nl_int_17_0 == (uintmax_t)nl_int_17_1);
        if (nl_binary_17) {
            _Bool nl_if_value_3_3;
            if (nl_local_9) {
                nl_if_value_3_3 = ((_Bool)0);
            } else {
                nl_if_value_3_3 = ((_Bool)1);
            }
            return nl_if_value_3_3;
        } else {
        }
        const pk_c69_ok_read_span_type_6 nl_actual_22_0 = nl_local_7;
        const size_t nl_actual_22_1 = nl_local_11;
        const pk_c69_ok_type_13 nl_call_22 = pank_next_item(nl_actual_22_0, nl_actual_22_1);
        const pk_c69_ok_type_13 nl_matched_2_25 = nl_call_22;
        if (nl_matched_2_25.tag == 1) {
            return nl_local_9;
        }
        else if (nl_matched_2_25.tag == 2) {
            const size_t nl_local_23 = nl_matched_2_25.some;
            (void)nl_local_23;
            const size_t nl_loop_next_3_0 = nl_local_23;
            nl_loop_carry_11 = nl_loop_next_3_0;
            continue;
        }
        else { abort(); }
    }
}

static _Bool pank_match_fstype(const pk_c69_ok_type_11 nl_local_3, const pk_c69_ok_type_11 nl_local_4)
{
    (void)nl_local_3;
    (void)nl_local_4;
    const pk_c69_ok_type_11 nl_matched_1_3 = nl_local_4;
    _Bool nl_match_value_1_3;
    switch (nl_matched_1_3.tag) {
    case 1: {
        const pk_c69_ok_type_11 nl_matched_2_3 = nl_local_3;
        _Bool nl_match_value_2_3;
        switch (nl_matched_2_3.tag) {
        case 1: {
            nl_match_value_2_3 = ((_Bool)1);
            break;
        }
        case 2: {
            const pk_c69_ok_read_span_type_6 nl_local_5 = nl_matched_2_3.some;
            (void)nl_local_5;
            nl_match_value_2_3 = ((_Bool)0);
            break;
        }
        default: abort();
        }
        nl_match_value_1_3 = nl_match_value_2_3;
        break;
    }
    case 2: {
        const pk_c69_ok_read_span_type_6 nl_local_5 = nl_matched_1_3.some;
        (void)nl_local_5;
        const pk_c69_ok_type_11 nl_matched_2_3 = nl_local_3;
        _Bool nl_match_value_2_3;
        switch (nl_matched_2_3.tag) {
        case 1: {
            const pk_c69_ok_read_span_type_6 nl_actual_6_0 = nl_local_5;
            const size_t nl_actual_6_1 = ((size_t)UINTMAX_C(0));
            const size_t nl_actual_6_2 = ((size_t)UINTMAX_C(0));
            const pk_c69_ok_read_span_type_6 nl_span_6 = { nl_actual_6_2 ? nl_actual_6_0.data + nl_actual_6_1 : NULL, nl_actual_6_2 };
            (void)nl_span_6;
            const pk_c69_ok_read_span_type_6 nl_actual_2_0 = nl_span_6;
            const pk_c69_ok_read_span_type_6 nl_actual_2_1 = nl_local_5;
            const _Bool nl_call_2 = pank_in_list(nl_actual_2_0, nl_actual_2_1);
            nl_match_value_2_3 = nl_call_2;
            break;
        }
        case 2: {
            const pk_c69_ok_read_span_type_6 nl_local_6 = nl_matched_2_3.some;
            (void)nl_local_6;
            const pk_c69_ok_read_span_type_6 nl_actual_2_0 = nl_local_6;
            const pk_c69_ok_read_span_type_6 nl_actual_2_1 = nl_local_5;
            const _Bool nl_call_2 = pank_in_list(nl_actual_2_0, nl_actual_2_1);
            nl_match_value_2_3 = nl_call_2;
            break;
        }
        default: abort();
        }
        nl_match_value_1_3 = nl_match_value_2_3;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_3;
}


