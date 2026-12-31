/* Generated from candidate.nl. Change that file, not this one.
 * newlangc 0.1.0 (P0 bootstrap), sources sha256:2ab869a6a8dff2a0ab41dbc5026a92f16499c2f05a7e1f7a83b62b691d2a8c05
 * --emit-c-library --contracts=check */
#include "emitted.h"

#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
_Static_assert(PTRDIFF_MAX == INTMAX_C(9223372036854775807), "NewLang range size mismatch");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_6;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_6;
static _Bool nl_fn_10(const nl_read_span_type_6 nl_local_20, const size_t nl_local_21, const size_t nl_local_22, const uint8_t nl_local_23);
static int32_t nl_fn_11(const nl_read_span_type_6 nl_local_7, const nl_write_span_type_6 nl_local_8, const uint8_t nl_local_9, const uint8_t nl_local_10, const uint8_t nl_local_11, const uint8_t nl_local_12);

static _Bool nl_fn_10(const nl_read_span_type_6 nl_local_20, const size_t nl_local_21, const size_t nl_local_22, const uint8_t nl_local_23)
{
    (void)nl_local_20;
    (void)nl_local_21;
    (void)nl_local_22;
    (void)nl_local_23;
    const nl_read_span_type_6 nl_actual_3_0 = nl_local_20;
    const size_t nl_span_length_3 = nl_actual_3_0.length;
    const size_t nl_int_5_0 = nl_span_length_3;
    const size_t nl_int_5_1 = ((size_t)UINTMAX_C(16));
    const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 != (uintmax_t)nl_int_5_1);
    _Bool nl_if_value_1_6;
    if (nl_binary_5) {
        nl_if_value_1_6 = 1;
    } else {
        const _Bool nl_binary_4 = nl_local_21 >= ((size_t)UINTMAX_C(16));
        _Bool nl_if_value_2_5;
        if (nl_binary_4) {
            nl_if_value_2_5 = 1;
        } else {
            const _Bool nl_binary_4 = nl_local_22 > ((size_t)UINTMAX_C(16));
            nl_if_value_2_5 = nl_binary_4;
        }
        nl_if_value_1_6 = nl_if_value_2_5;
    }
    if (nl_if_value_1_6) {
        return ((_Bool)0);
    } else {
    }
    size_t nl_loop_carry_11 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_24 = nl_loop_carry_11;
        (void)nl_local_24;
        const nl_read_span_type_6 nl_actual_3_0 = nl_local_20;
        const size_t nl_span_length_3 = nl_actual_3_0.length;
        const size_t nl_int_5_0 = nl_span_length_3;
        const size_t nl_int_5_1 = ((size_t)UINTMAX_C(16));
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 == (uintmax_t)nl_int_5_1);
        if (!(nl_binary_5)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        const _Bool nl_binary_10 = nl_local_21 < ((size_t)UINTMAX_C(16));
        _Bool nl_if_value_2_11;
        if (nl_binary_10) {
            const _Bool nl_binary_4 = nl_local_22 <= ((size_t)UINTMAX_C(16));
            _Bool nl_if_value_3_5;
            if (nl_binary_4) {
                const _Bool nl_binary_4 = nl_local_24 <= nl_local_22;
                nl_if_value_3_5 = nl_binary_4;
            } else {
                nl_if_value_3_5 = 0;
            }
            nl_if_value_2_11 = nl_if_value_3_5;
        } else {
            nl_if_value_2_11 = 0;
        }
        if (!(nl_if_value_2_11)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        const _Bool nl_binary_16 = nl_local_24 < nl_local_22;
        if (nl_binary_16) {
            const _Bool nl_binary_4 = nl_local_24 < ((size_t)UINTMAX_C(16));
            if (!(nl_binary_4)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            size_t nl_block_result_7;
            {
                const size_t nl_int_10_0 = nl_local_21;
                const size_t nl_int_10_1 = nl_local_24;
                const size_t nl_binary_10 = (size_t)((uintmax_t)nl_int_10_0 + (uintmax_t)nl_int_10_1);
                nl_block_result_7 = nl_binary_10;
            }
            const size_t nl_int_12_0 = nl_block_result_7;
            const size_t nl_int_12_1 = ((size_t)UINTMAX_C(16));
            const size_t nl_binary_12 = (size_t)((uintmax_t)nl_int_12_0 % (uintmax_t)nl_int_12_1);
            const size_t nl_local_25 = nl_binary_12;
            (void)nl_local_25;
            const size_t nl_int_18_0 = nl_local_25;
            const nl_read_span_type_6 nl_actual_17_0 = nl_local_20;
            const size_t nl_span_length_17 = nl_actual_17_0.length;
            const size_t nl_int_18_1 = nl_span_length_17;
            const _Bool nl_binary_18 = (_Bool)((uintmax_t)nl_int_18_0 < (uintmax_t)nl_int_18_1);
            if (!(nl_binary_18)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            const nl_read_span_type_6 nl_actual_23_0 = nl_local_20;
            const size_t nl_actual_23_1 = nl_local_25;
            const uint8_t *const nl_span_23 = nl_actual_23_0.data + nl_actual_23_1;
            (void)nl_span_23;
            const uint8_t nl_read_24 = *nl_span_23;
            const uint8_t nl_int_26_0 = nl_read_24;
            const uint8_t nl_int_26_1 = nl_local_23;
            const _Bool nl_binary_26 = (_Bool)((uintmax_t)nl_int_26_0 == (uintmax_t)nl_int_26_1);
            if (nl_binary_26) {
                return ((_Bool)1);
            } else {
                const size_t nl_int_4_0 = nl_local_24;
                const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                const size_t nl_loop_next_5_0 = nl_binary_4;
                nl_loop_carry_11 = nl_loop_next_5_0;
                continue;
            }
        } else {
            return ((_Bool)0);
        }
    }
}

static int32_t nl_fn_11(const nl_read_span_type_6 nl_local_7, const nl_write_span_type_6 nl_local_8, const uint8_t nl_local_9, const uint8_t nl_local_10, const uint8_t nl_local_11, const uint8_t nl_local_12)
{
    (void)nl_local_7;
    (void)nl_local_8;
    (void)nl_local_9;
    (void)nl_local_10;
    (void)nl_local_11;
    (void)nl_local_12;
    const nl_read_span_type_6 nl_actual_3_0 = nl_local_7;
    const size_t nl_span_length_3 = nl_actual_3_0.length;
    const size_t nl_int_5_0 = nl_span_length_3;
    const size_t nl_int_5_1 = ((size_t)UINTMAX_C(16));
    const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 != (uintmax_t)nl_int_5_1);
    _Bool nl_if_value_1_6;
    if (nl_binary_5) {
        nl_if_value_1_6 = 1;
    } else {
        const nl_write_span_type_6 nl_actual_3_0 = nl_local_8;
        const size_t nl_span_length_3 = nl_actual_3_0.length;
        const size_t nl_int_5_0 = nl_span_length_3;
        const size_t nl_int_5_1 = ((size_t)UINTMAX_C(16));
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 != (uintmax_t)nl_int_5_1);
        nl_if_value_1_6 = nl_binary_5;
    }
    if (nl_if_value_1_6) {
        return ((int32_t)(-INTMAX_C(0) - INTMAX_C(1)));
    } else {
    }
    const uint8_t nl_int_12_0 = nl_local_9;
    const uint8_t nl_int_12_1 = 16;
    const _Bool nl_binary_12 = (_Bool)((uintmax_t)nl_int_12_0 >= (uintmax_t)nl_int_12_1);
    _Bool nl_if_value_1_13;
    if (nl_binary_12) {
        nl_if_value_1_13 = 1;
    } else {
        const uint8_t nl_int_4_0 = nl_local_10;
        const uint8_t nl_int_4_1 = 16;
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 > (uintmax_t)nl_int_4_1);
        _Bool nl_if_value_2_5;
        if (nl_binary_4) {
            nl_if_value_2_5 = 1;
        } else {
            const uint8_t nl_int_4_0 = nl_local_12;
            const uint8_t nl_int_4_1 = 16;
            const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 > (uintmax_t)nl_int_4_1);
            nl_if_value_2_5 = nl_binary_4;
        }
        nl_if_value_1_13 = nl_if_value_2_5;
    }
    if (nl_if_value_1_13) {
        return ((int32_t)(-INTMAX_C(0) - INTMAX_C(1)));
    } else {
    }
    const size_t nl_local_13 = (size_t)nl_local_9;
    (void)nl_local_13;
    const size_t nl_local_14 = (size_t)nl_local_10;
    (void)nl_local_14;
    const size_t nl_local_15 = (size_t)nl_local_12;
    (void)nl_local_15;
    const _Bool nl_binary_31 = nl_local_13 < ((size_t)UINTMAX_C(16));
    _Bool nl_if_value_1_32;
    if (nl_binary_31) {
        const _Bool nl_binary_4 = nl_local_14 <= ((size_t)UINTMAX_C(16));
        _Bool nl_if_value_2_5;
        if (nl_binary_4) {
            const _Bool nl_binary_4 = nl_local_15 <= ((size_t)UINTMAX_C(16));
            nl_if_value_2_5 = nl_binary_4;
        } else {
            nl_if_value_2_5 = 0;
        }
        nl_if_value_1_32 = nl_if_value_2_5;
    } else {
        nl_if_value_1_32 = 0;
    }
    if (!(nl_if_value_1_32)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    size_t nl_loop_carry_37 = ((size_t)UINTMAX_C(0));
    size_t nl_loop_carry_37_1 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_16 = nl_loop_carry_37;
        (void)nl_local_16;
        const size_t nl_local_17 = nl_loop_carry_37_1;
        (void)nl_local_17;
        const nl_read_span_type_6 nl_actual_3_0 = nl_local_7;
        const size_t nl_span_length_3 = nl_actual_3_0.length;
        const size_t nl_int_5_0 = nl_span_length_3;
        const size_t nl_int_5_1 = ((size_t)UINTMAX_C(16));
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 == (uintmax_t)nl_int_5_1);
        _Bool nl_if_value_2_6;
        if (nl_binary_5) {
            const nl_write_span_type_6 nl_actual_3_0 = nl_local_8;
            const size_t nl_span_length_3 = nl_actual_3_0.length;
            const size_t nl_int_5_0 = nl_span_length_3;
            const size_t nl_int_5_1 = ((size_t)UINTMAX_C(16));
            const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 == (uintmax_t)nl_int_5_1);
            nl_if_value_2_6 = nl_binary_5;
        } else {
            nl_if_value_2_6 = 0;
        }
        if (!(nl_if_value_2_6)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        const _Bool nl_binary_11 = nl_local_13 < ((size_t)UINTMAX_C(16));
        _Bool nl_if_value_2_12;
        if (nl_binary_11) {
            const _Bool nl_binary_4 = nl_local_14 <= ((size_t)UINTMAX_C(16));
            _Bool nl_if_value_3_5;
            if (nl_binary_4) {
                const _Bool nl_binary_4 = nl_local_15 <= ((size_t)UINTMAX_C(16));
                nl_if_value_3_5 = nl_binary_4;
            } else {
                nl_if_value_3_5 = 0;
            }
            nl_if_value_2_12 = nl_if_value_3_5;
        } else {
            nl_if_value_2_12 = 0;
        }
        if (!(nl_if_value_2_12)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        const _Bool nl_binary_17 = nl_local_16 <= nl_local_14;
        _Bool nl_if_value_2_18;
        if (nl_binary_17) {
            const _Bool nl_binary_4 = nl_local_17 <= nl_local_16;
            nl_if_value_2_18 = nl_binary_4;
        } else {
            nl_if_value_2_18 = 0;
        }
        if (!(nl_if_value_2_18)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        const _Bool nl_binary_23 = nl_local_16 < nl_local_14;
        if (nl_binary_23) {
            const _Bool nl_binary_4 = nl_local_16 < ((size_t)UINTMAX_C(16));
            if (!(nl_binary_4)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            size_t nl_block_result_7;
            {
                const size_t nl_int_10_0 = nl_local_13;
                const size_t nl_int_10_1 = nl_local_16;
                const size_t nl_binary_10 = (size_t)((uintmax_t)nl_int_10_0 + (uintmax_t)nl_int_10_1);
                nl_block_result_7 = nl_binary_10;
            }
            const size_t nl_int_12_0 = nl_block_result_7;
            const size_t nl_int_12_1 = ((size_t)UINTMAX_C(16));
            const size_t nl_binary_12 = (size_t)((uintmax_t)nl_int_12_0 % (uintmax_t)nl_int_12_1);
            const size_t nl_local_18 = nl_binary_12;
            (void)nl_local_18;
            const size_t nl_int_18_0 = nl_local_18;
            const nl_read_span_type_6 nl_actual_17_0 = nl_local_7;
            const size_t nl_span_length_17 = nl_actual_17_0.length;
            const size_t nl_int_18_1 = nl_span_length_17;
            const _Bool nl_binary_18 = (_Bool)((uintmax_t)nl_int_18_0 < (uintmax_t)nl_int_18_1);
            if (!(nl_binary_18)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            const nl_read_span_type_6 nl_actual_23_0 = nl_local_7;
            const size_t nl_actual_23_1 = nl_local_18;
            const uint8_t *const nl_span_23 = nl_actual_23_0.data + nl_actual_23_1;
            (void)nl_span_23;
            const uint8_t nl_read_24 = *nl_span_23;
            const uint8_t nl_local_19 = nl_read_24;
            (void)nl_local_19;
            const uint8_t nl_int_29_0 = nl_local_19;
            const uint8_t nl_int_29_1 = nl_local_11;
            const _Bool nl_binary_29 = (_Bool)((uintmax_t)nl_int_29_0 >= (uintmax_t)nl_int_29_1);
            _Bool nl_if_value_3_30;
            if (nl_binary_29) {
                const nl_read_span_type_6 nl_actual_2_0 = nl_local_7;
                const size_t nl_actual_2_1 = nl_local_13;
                const size_t nl_actual_2_2 = nl_local_16;
                const uint8_t nl_actual_2_3 = nl_local_19;
                const _Bool nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2, nl_actual_2_3);
                const _Bool nl_binary_7 = !nl_call_2;
                nl_if_value_3_30 = nl_binary_7;
            } else {
                nl_if_value_3_30 = 0;
            }
            if (nl_if_value_3_30) {
                const size_t nl_int_4_0 = nl_local_16;
                const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                const size_t nl_loop_next_8_0 = nl_binary_4;
                const size_t nl_int_7_0 = nl_local_17;
                const size_t nl_int_7_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_7 = (size_t)((uintmax_t)nl_int_7_0 + (uintmax_t)nl_int_7_1);
                const size_t nl_loop_next_8_1 = nl_binary_7;
                nl_loop_carry_37 = nl_loop_next_8_0;
                nl_loop_carry_37_1 = nl_loop_next_8_1;
                continue;
            } else {
                const size_t nl_int_4_0 = nl_local_16;
                const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                const size_t nl_loop_next_6_0 = nl_binary_4;
                const size_t nl_loop_next_6_1 = nl_local_17;
                nl_loop_carry_37 = nl_loop_next_6_0;
                nl_loop_carry_37_1 = nl_loop_next_6_1;
                continue;
            }
        } else {
            const _Bool nl_binary_4 = nl_local_17 > nl_local_15;
            if (nl_binary_4) {
                return ((int32_t)(-INTMAX_C(1) - INTMAX_C(1)));
            } else {
                size_t nl_loop_carry_4_in1 = ((size_t)UINTMAX_C(0));
                size_t nl_loop_carry_4_in1_1 = ((size_t)UINTMAX_C(0));
                for (;;) {
                    const size_t nl_local_18 = nl_loop_carry_4_in1;
                    (void)nl_local_18;
                    const size_t nl_local_19 = nl_loop_carry_4_in1_1;
                    (void)nl_local_19;
                    const nl_read_span_type_6 nl_actual_3_0 = nl_local_7;
                    const size_t nl_span_length_3 = nl_actual_3_0.length;
                    const size_t nl_int_5_0 = nl_span_length_3;
                    const size_t nl_int_5_1 = ((size_t)UINTMAX_C(16));
                    const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 == (uintmax_t)nl_int_5_1);
                    _Bool nl_if_value_5_6;
                    if (nl_binary_5) {
                        const nl_write_span_type_6 nl_actual_3_0 = nl_local_8;
                        const size_t nl_span_length_3 = nl_actual_3_0.length;
                        const size_t nl_int_5_0 = nl_span_length_3;
                        const size_t nl_int_5_1 = ((size_t)UINTMAX_C(16));
                        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 == (uintmax_t)nl_int_5_1);
                        nl_if_value_5_6 = nl_binary_5;
                    } else {
                        nl_if_value_5_6 = 0;
                    }
                    if (!(nl_if_value_5_6)) {
                        fputs("NewLang: assertion failed\n", stderr);
                        abort();
                    }
                    const _Bool nl_binary_11 = nl_local_13 < ((size_t)UINTMAX_C(16));
                    _Bool nl_if_value_5_12;
                    if (nl_binary_11) {
                        const _Bool nl_binary_4 = nl_local_14 <= ((size_t)UINTMAX_C(16));
                        _Bool nl_if_value_6_5;
                        if (nl_binary_4) {
                            const _Bool nl_binary_4 = nl_local_15 <= ((size_t)UINTMAX_C(16));
                            nl_if_value_6_5 = nl_binary_4;
                        } else {
                            nl_if_value_6_5 = 0;
                        }
                        nl_if_value_5_12 = nl_if_value_6_5;
                    } else {
                        nl_if_value_5_12 = 0;
                    }
                    if (!(nl_if_value_5_12)) {
                        fputs("NewLang: assertion failed\n", stderr);
                        abort();
                    }
                    const _Bool nl_binary_17 = nl_local_17 <= nl_local_15;
                    _Bool nl_if_value_5_18;
                    if (nl_binary_17) {
                        const _Bool nl_binary_4 = nl_local_18 <= nl_local_14;
                        _Bool nl_if_value_6_5;
                        if (nl_binary_4) {
                            const _Bool nl_binary_4 = nl_local_19 <= nl_local_18;
                            _Bool nl_if_value_7_5;
                            if (nl_binary_4) {
                                const _Bool nl_binary_4 = nl_local_19 <= nl_local_17;
                                nl_if_value_7_5 = nl_binary_4;
                            } else {
                                nl_if_value_7_5 = 0;
                            }
                            nl_if_value_6_5 = nl_if_value_7_5;
                        } else {
                            nl_if_value_6_5 = 0;
                        }
                        nl_if_value_5_18 = nl_if_value_6_5;
                    } else {
                        nl_if_value_5_18 = 0;
                    }
                    if (!(nl_if_value_5_18)) {
                        fputs("NewLang: assertion failed\n", stderr);
                        abort();
                    }
                    const _Bool nl_binary_23 = nl_local_18 < nl_local_14;
                    if (nl_binary_23) {
                        const _Bool nl_binary_4 = nl_local_18 < ((size_t)UINTMAX_C(16));
                        if (!(nl_binary_4)) {
                            fputs("NewLang: assertion failed\n", stderr);
                            abort();
                        }
                        size_t nl_block_result_7;
                        {
                            const size_t nl_int_10_0 = nl_local_13;
                            const size_t nl_int_10_1 = nl_local_18;
                            const size_t nl_binary_10 = (size_t)((uintmax_t)nl_int_10_0 + (uintmax_t)nl_int_10_1);
                            nl_block_result_7 = nl_binary_10;
                        }
                        const size_t nl_int_12_0 = nl_block_result_7;
                        const size_t nl_int_12_1 = ((size_t)UINTMAX_C(16));
                        const size_t nl_binary_12 = (size_t)((uintmax_t)nl_int_12_0 % (uintmax_t)nl_int_12_1);
                        const size_t nl_local_20 = nl_binary_12;
                        (void)nl_local_20;
                        const size_t nl_int_18_0 = nl_local_20;
                        const nl_read_span_type_6 nl_actual_17_0 = nl_local_7;
                        const size_t nl_span_length_17 = nl_actual_17_0.length;
                        const size_t nl_int_18_1 = nl_span_length_17;
                        const _Bool nl_binary_18 = (_Bool)((uintmax_t)nl_int_18_0 < (uintmax_t)nl_int_18_1);
                        if (!(nl_binary_18)) {
                            fputs("NewLang: assertion failed\n", stderr);
                            abort();
                        }
                        const nl_read_span_type_6 nl_actual_23_0 = nl_local_7;
                        const size_t nl_actual_23_1 = nl_local_20;
                        const uint8_t *const nl_span_23 = nl_actual_23_0.data + nl_actual_23_1;
                        (void)nl_span_23;
                        const uint8_t nl_read_24 = *nl_span_23;
                        const uint8_t nl_local_21 = nl_read_24;
                        (void)nl_local_21;
                        const uint8_t nl_int_29_0 = nl_local_21;
                        const uint8_t nl_int_29_1 = nl_local_11;
                        const _Bool nl_binary_29 = (_Bool)((uintmax_t)nl_int_29_0 >= (uintmax_t)nl_int_29_1);
                        _Bool nl_if_value_6_30;
                        if (nl_binary_29) {
                            const nl_read_span_type_6 nl_actual_2_0 = nl_local_7;
                            const size_t nl_actual_2_1 = nl_local_13;
                            const size_t nl_actual_2_2 = nl_local_18;
                            const uint8_t nl_actual_2_3 = nl_local_21;
                            const _Bool nl_call_2 = nl_fn_10(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2, nl_actual_2_3);
                            const _Bool nl_binary_7 = !nl_call_2;
                            nl_if_value_6_30 = nl_binary_7;
                        } else {
                            nl_if_value_6_30 = 0;
                        }
                        if (nl_if_value_6_30) {
                            const _Bool nl_binary_4 = nl_local_19 < nl_local_17;
                            if (nl_binary_4) {
                                const size_t nl_int_5_0 = nl_local_19;
                                const nl_write_span_type_6 nl_actual_4_0 = nl_local_8;
                                const size_t nl_span_length_4 = nl_actual_4_0.length;
                                const size_t nl_int_5_1 = nl_span_length_4;
                                const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
                                if (!(nl_binary_5)) {
                                    fputs("NewLang: assertion failed\n", stderr);
                                    abort();
                                }
                                const nl_write_span_type_6 nl_actual_11_0 = nl_local_8;
                                const size_t nl_actual_11_1 = nl_local_19;
                                uint8_t *const nl_span_11 = nl_actual_11_0.data + nl_actual_11_1;
                                (void)nl_span_11;
                                const uint8_t nl_incoming_8 = nl_local_21;
                                *nl_span_11 = nl_incoming_8;
                                const size_t nl_int_16_0 = nl_local_18;
                                const size_t nl_int_16_1 = ((size_t)UINTMAX_C(1));
                                const size_t nl_binary_16 = (size_t)((uintmax_t)nl_int_16_0 + (uintmax_t)nl_int_16_1);
                                const size_t nl_loop_next_20_0 = nl_binary_16;
                                const size_t nl_int_19_0 = nl_local_19;
                                const size_t nl_int_19_1 = ((size_t)UINTMAX_C(1));
                                const size_t nl_binary_19 = (size_t)((uintmax_t)nl_int_19_0 + (uintmax_t)nl_int_19_1);
                                const size_t nl_loop_next_20_1 = nl_binary_19;
                                nl_loop_carry_4_in1 = nl_loop_next_20_0;
                                nl_loop_carry_4_in1_1 = nl_loop_next_20_1;
                                continue;
                            } else {
                                const size_t nl_int_4_0 = nl_local_18;
                                const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                                const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                                const size_t nl_loop_next_6_0 = nl_binary_4;
                                const size_t nl_loop_next_6_1 = nl_local_19;
                                nl_loop_carry_4_in1 = nl_loop_next_6_0;
                                nl_loop_carry_4_in1_1 = nl_loop_next_6_1;
                                continue;
                            }
                        } else {
                            const size_t nl_int_4_0 = nl_local_18;
                            const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                            const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                            const size_t nl_loop_next_6_0 = nl_binary_4;
                            const size_t nl_loop_next_6_1 = nl_local_19;
                            nl_loop_carry_4_in1 = nl_loop_next_6_0;
                            nl_loop_carry_4_in1_1 = nl_loop_next_6_1;
                            continue;
                        }
                    } else {
                        return (int32_t)nl_local_19;
                    }
                }
            }
        }
    }
}

#include <stdio.h>
#include <stdlib.h>

static _Noreturn void nl_refuse(const char *function, const char *argument,
                                const char *reason)
{
    fprintf(stderr, "NewLang: %s: %s: %s\n", function, argument, reason);
    abort();
}
static inline uintptr_t nl_range_end(const char *function, const char *argument,
                                     const void *start, size_t count, size_t size,
                                     size_t alignment)
{
    const uintptr_t first = (uintptr_t)start;
    if (count > PTRDIFF_MAX / size)
        nl_refuse(function, argument, "2: the range is larger than PTRDIFF_MAX bytes");
    if (count * size > UINTPTR_MAX - first)
        nl_refuse(function, argument, "3: the range passes the last address");
    if (count && first % alignment)
        nl_refuse(function, argument, "5: the address does not suit the type");
    return first + count * size;
}

int32_t select_bytes(const uint8_t *nl_a0, size_t nl_n0, uint8_t *nl_a1, size_t nl_n1, uint8_t nl_a2, uint8_t nl_a3, uint8_t nl_a4, uint8_t nl_a5)
{
    if (!nl_a0)
        nl_refuse("select_bytes", "input", "1: the pointer is NULL");
    if (!nl_a1)
        nl_refuse("select_bytes", "out", "1: the pointer is NULL");
    (void)nl_range_end("select_bytes", "input", nl_a0, nl_n0, sizeof(uint8_t), _Alignof(uint8_t));
    (void)nl_range_end("select_bytes", "out", nl_a1, nl_n1, sizeof(uint8_t), _Alignof(uint8_t));
    return nl_fn_11((nl_read_span_type_6){nl_a0, nl_n0}, (nl_write_span_type_6){nl_a1, nl_n1}, nl_a2, nl_a3, nl_a4, nl_a5);
}
