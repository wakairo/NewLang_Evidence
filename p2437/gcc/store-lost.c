#include <stdint.h>
#include <stdio.h>
typedef struct { uint8_t f0; uint8_t f1; uint8_t f2; } type_12;
typedef struct { uint8_t elements[3]; } type_10;
typedef struct { uint8_t *data; size_t length; } write_span_type_10;
__attribute__((noinline)) type_12 fn_10(type_10 *const local_5, type_10 *const local_6, const uint8_t local_7, const size_t local_8)
{
    type_10 *const actual_3_0 = local_5;
    const write_span_type_10 span_3 = { actual_3_0->elements, 3 };
    type_10 *const actual_7_0 = local_6;
    const write_span_type_10 span_7 = { actual_7_0->elements, 3 };
    const write_span_type_10 local_10 = span_7;
    uint8_t local_11 = 1;
    uint8_t local_12 = 0;
    uint8_t local_13 = 3;
    size_t loop_carry_20 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t local_14 = loop_carry_20;
        const _Bool binary_4 = local_14 < local_8;
        if (binary_4) {
            const _Bool binary_4 = local_14 < ((size_t)UINTMAX_C(2));
            if (binary_4) {
                const uint8_t local_15 = local_13;
                const uint8_t int_7_0 = local_15;
                const uint8_t int_7_1 = 255;
                const _Bool binary_7 = (_Bool)((uintmax_t)int_7_0 < (uintmax_t)int_7_1);
                uint8_t if_value_4_8;
                if (binary_7) {
                    if_value_4_8 = binary_4;
                } else {
                    if_value_4_8 = 0;
                }
                const uint8_t local_16 = if_value_4_8;
                {
                    uint8_t *const local_17 = &local_12;
                    const uint8_t incoming_13 = local_16;
                }
            } else {
                if (binary_4) {
                    const uint8_t local_15 = 0;
                    {
                        uint8_t *const local_16 = &local_13;
                        const uint8_t incoming_7 = local_15;
                    }
                    const uint8_t local_17 = local_7;
                    {
                        uint8_t *const local_18 = &local_11;
                        const uint8_t incoming_16 = local_17;
                    }
                }
                const uint8_t int_9_0 = local_7;
                const uint8_t int_9_1 = 5;
                const _Bool binary_9 = (_Bool)((uintmax_t)int_9_0 < (uintmax_t)int_9_1);
                if (binary_9) {
                    const _Bool binary_4 = local_14 < ((size_t)UINTMAX_C(3));
                    if (binary_4) {
                        const uint8_t local_15 = 0;
                        const write_span_type_10 actual_8_0 = local_10;
                        const size_t actual_8_1 = local_14;
                        uint8_t *const span_8 = actual_8_0.data + actual_8_1;
                        const uint8_t incoming_5 = local_15;
                        *span_8 = incoming_5;
                    }
                }
            }
            const size_t int_9_0 = local_14;
            const size_t int_9_1 = ((size_t)UINTMAX_C(1));
            const size_t binary_9 = (size_t)((uintmax_t)int_9_0 + (uintmax_t)int_9_1);
            const size_t loop_next_10_0 = binary_9;
            loop_carry_20 = loop_next_10_0;
        } else {
            break;
        }
    }
    const uint8_t member_24 = local_11;
    const uint8_t member_26 = local_12;
    const uint8_t member_28 = local_13;
    const type_12 product_22 = { .f0 = member_24, .f1 = member_26, .f2 = member_28, };
    return product_22;
}
int main(){ type_10 a={{1,2,3}},b={{4,5,6}},c={{4,5,6}}; type_12 o=fn_10(&a,&b,0,3),p=fn_10(&a,&c,1,4);
printf("%d %d %d ys2=%d | %d %d %d zs2=%d\n",o.f0,o.f1,o.f2,b.elements[2],p.f0,p.f1,p.f2,c.elements[2]);return 0;}