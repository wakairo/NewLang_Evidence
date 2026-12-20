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
typedef struct { uint8_t f0; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
static uint8_t nl_fn_11(void);
static void nl_fn_10(void);

static uint8_t nl_fn_11(void)
{
void *heap[3]={0}; (void)heap;
uint8_t grant_result_3;
_Static_assert(sizeof(nl_type_10)==1 && _Alignof(nl_type_10)==1 && _Alignof(max_align_t)>=1, "scalar grant layout");
void *trial3=malloc(sizeof(nl_type_10));
if(!trial3){
uint8_t t3=(uint8_t)UINTMAX_C(0); (void)t3;
uint8_t t2=t3; (void)t2;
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
nl_type_10 t18=(nl_type_10){.f0=t19,}; (void)t18;
size_t t16=t17; *(nl_type_10 *)heap[t17]=t18; (void)t16;
size_t t15=t16; (void)t15;
size_t t14=t15; (void)t14;
size_t b7=t14; (void)b7;
size_t t26=b7; (void)t26;
size_t t28=t26; (void)t28;
size_t b9=t28; (void)b9;
size_t t32=b7; (void)t32;
size_t t34=t32; (void)t34;
size_t t31=t34; (void)t31;
nl_type_10 t35=*(nl_type_10 *)heap[t31]; (void)t35;
nl_type_10 t25=t35; (void)t25;
nl_type_10 t24=t25; (void)t24;
nl_type_10 b10=t24; (void)b10;
size_t t41=b7; (void)t41;
size_t t40=t41; (void)t40;
size_t t39=t40; (void)t39;
size_t t38=t39; (void)t38;
size_t b12=t38; (void)b12;
size_t t46=b12; (void)t46;
size_t t45=t46; (void)t45;
size_t b13=t45; (void)b13;
size_t t53=b2; (void)t53;
size_t t54=b13; (void)t54;
free(heap[t53]);
uint8_t t56=b10.f0; (void)t56;
uint8_t t2=t56; (void)t2;
grant_result_3=t2;
}
uint8_t t3=grant_result_3; (void)t3;
uint8_t t1=t3; (void)t1;
return t1;
}

static void nl_fn_10(void)
{
    const uint8_t nl_call_2 = nl_fn_11();
    const uint8_t nl_local_1 = nl_call_2;
    (void)nl_local_1;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
