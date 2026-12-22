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
typedef struct { uint8_t f0; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 1 && _Alignof(nl_type_11) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_type_11 variant_2; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_2) == 1 && sizeof(nl_type_11) == 1 && _Alignof(nl_type_11) == 1, "NewLang payload target layout");
static nl_type_10 nl_fn_11(void);
static void nl_fn_10(void);

static nl_type_10 nl_fn_11(void)
{
void *heap[3]={0}; (void)heap;
nl_type_10 grant_result_3;
_Static_assert(sizeof(nl_type_11)==1 && _Alignof(nl_type_11)==1 && _Alignof(max_align_t)>=1, "scalar grant layout");
void *trial3=malloc(sizeof(nl_type_11));
if(!trial3){
nl_type_10 t3={.tag=1}; (void)t3;
nl_type_10 t2=t3; (void)t2;
grant_result_3=t2;
}
else {
heap[1]=trial3; size_t b1=1; (void)b1;
size_t t3=b1; (void)t3;
size_t b2=t3; (void)b2;
size_t b3=t3; (void)b3;
size_t t8=b3; (void)t8;
size_t t7=t8; (void)t7;
size_t b4=t7; (void)b4;
size_t t11=0; (void)t11;
size_t b5=t11; (void)b5;
size_t t17=b4; (void)t17;
uint8_t t19=(uint8_t)UINTMAX_C(41); (void)t19;
nl_type_11 t18=(nl_type_11){.f0=t19,}; (void)t18;
size_t t16=t17; *(nl_type_11 *)heap[t17]=t18; (void)t16;
size_t t15=t16; (void)t15;
size_t t14=t15; (void)t14;
size_t b7=t14; (void)b7;
size_t t26=b7; (void)t26;
size_t t28=t26; (void)t28;
size_t b9=t28; (void)b9;
size_t t32=b9; (void)t32;
uint8_t t34=(uint8_t)UINTMAX_C(42); (void)t34;
nl_type_11 t33=(nl_type_11){.f0=t34,}; (void)t33;
*(nl_type_11 *)heap[t32]=t33;
size_t t39=b7; (void)t39;
size_t t41=t39; (void)t41;
size_t b11=t41; (void)b11;
size_t t44=b11; (void)t44;
nl_type_11 t45=*(nl_type_11 *)heap[t44]; (void)t45;
nl_type_11 t38=t45; (void)t38;
nl_type_11 t37=t38; (void)t37;
nl_type_11 b12=t37; (void)b12;
size_t t51=b7; (void)t51;
size_t t50=t51; (void)t50;
size_t t49=t50; (void)t49;
size_t t48=t49; (void)t48;
size_t b14=t48; (void)b14;
size_t t56=b14; (void)t56;
size_t t55=t56; (void)t55;
size_t b15=t55; (void)b15;
size_t t63=b2; (void)t63;
size_t t64=b15; (void)t64;
free(heap[t63]);
uint8_t t66=b12.f0; (void)t66;
uint8_t t67=(uint8_t)UINTMAX_C(42); (void)t67;
_Bool t68=t66 == t67; (void)t68;
nl_type_10 selection1;
if (t68) {
nl_type_11 t2=b12; (void)t2;
nl_type_10 t3={.tag=2, .variant_2=t2}; (void)t3;
nl_type_10 t1=t3; (void)t1;
selection1=t1;
} else {
nl_type_10 t2={.tag=1}; (void)t2;
nl_type_10 t1=t2; (void)t1;
selection1=t1;
}
nl_type_10 t69=selection1; (void)t69;
nl_type_10 t2=t69; (void)t2;
grant_result_3=t2;
}
nl_type_10 t3=grant_result_3; (void)t3;
nl_type_10 t1=t3; (void)t1;
return t1;
}

static void nl_fn_10(void)
{
    const nl_type_10 nl_call_2 = nl_fn_11();
    const nl_type_10 nl_local_1 = nl_call_2;
    (void)nl_local_1;
    const nl_type_10 nl_matched_1_6 = nl_local_1;
    uint8_t nl_match_value_1_6;
    switch (nl_matched_1_6.tag) {
    case 1: {
        nl_match_value_1_6 = 0;
        break;
    }
    case 2: {
        const nl_type_11 nl_local_2 = nl_matched_1_6.variant_2;
        (void)nl_local_2;
        nl_match_value_1_6 = nl_local_2.f0;
        break;
    }
    default: abort();
    }
    const uint8_t nl_local_2 = nl_match_value_1_6;
    (void)nl_local_2;
    const uint8_t nl_int_11_0 = nl_local_2;
    const uint8_t nl_int_11_1 = 42;
    const _Bool nl_binary_11 = (_Bool)((uintmax_t)nl_int_11_0 == (uintmax_t)nl_int_11_1);
    if (!(nl_binary_11)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
