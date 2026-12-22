#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
_Static_assert(SIZE_MAX==UINTMAX_C(18446744073709551615) && sizeof(size_t)==8 && _Alignof(size_t)==8, "usize layout");
struct g12 { unsigned tag; uintptr_t ptr; };
_Static_assert(sizeof(struct g12)==16 && _Alignof(struct g12)==8, "link layout");
struct g10 {
struct g12 f0;
struct g12 f1;
uint8_t f2;
};
_Static_assert(sizeof(struct g10)==40 && _Alignof(struct g10)==8, "node layout");
_Static_assert(offsetof(struct g10, f0)==0, "node offset");
_Static_assert(offsetof(struct g10, f1)==16, "node offset");
_Static_assert(offsetof(struct g10, f2)==32, "node offset");
int main(void){
void *trial3=malloc(sizeof(struct g10));
if(!trial3){
uint8_t t3=0; (void)t3;
}
else {
uintptr_t b1=(uintptr_t)trial3; (void)b1;
size_t t3=0; (void)t3;
size_t b2=t3; (void)b2;
uintptr_t t6=b1; (void)t6;
uintptr_t b3=t6; (void)b3;
uintptr_t b4=t6; (void)b4;
uintptr_t t10=b3; (void)t10;
uintptr_t b5=t10; (void)b5;
uintptr_t t14=b4; (void)t14;
uintptr_t t13=t14; (void)t13;
uintptr_t b6=t13; (void)b6;
uintptr_t t20=b6; (void)t20;
struct g12 t22=(struct g12){0u,0}; (void)t22;
struct g12 t24=(struct g12){0u,0}; (void)t24;
uint8_t t26=(uint8_t)UINTMAX_C(1); (void)t26;
struct g10 t21=(struct g10){.f0=t22,.f1=t24,.f2=t26,}; (void)t21;
uintptr_t t19=t20; *(struct g10 *)(void *)t20=t21; (void)t19;
uintptr_t t18=t19; (void)t18;
uintptr_t t17=t18; (void)t17;
uintptr_t b8=t17; (void)b8;
void *trial32=malloc(sizeof(struct g10));
if(!trial32){
uintptr_t t6=b8; (void)t6;
uintptr_t t5=t6; (void)t5;
uintptr_t t4=t5; (void)t4;
uintptr_t t3=t4; (void)t3;
uintptr_t b10=t3; (void)b10;
uintptr_t t11=b10; (void)t11;
uintptr_t t10=t11; (void)t10;
uintptr_t b11=t10; (void)b11;
uintptr_t t15=b5; (void)t15;
uintptr_t t16=b11; (void)t16;
free((void *)t15);
uint8_t t21=0; (void)t21;
}
else {
uintptr_t b9=(uintptr_t)trial32; (void)b9;
uintptr_t t3=b9; (void)t3;
uintptr_t b10=t3; (void)b10;
uintptr_t b11=t3; (void)b11;
uintptr_t t7=b10; (void)t7;
uintptr_t b12=t7; (void)b12;
uintptr_t t11=b11; (void)t11;
uintptr_t t10=t11; (void)t10;
uintptr_t b13=t10; (void)b13;
uintptr_t t17=b13; (void)t17;
struct g12 t19=(struct g12){0u,0}; (void)t19;
struct g12 t21=(struct g12){0u,0}; (void)t21;
uint8_t t23=(uint8_t)UINTMAX_C(2); (void)t23;
struct g10 t18=(struct g10){.f0=t19,.f1=t21,.f2=t23,}; (void)t18;
uintptr_t t16=t17; *(struct g10 *)(void *)t17=t18; (void)t16;
uintptr_t t15=t16; (void)t15;
uintptr_t t14=t15; (void)t14;
uintptr_t b15=t14; (void)b15;
uintptr_t t30=b8; (void)t30;
uintptr_t t32=t30; (void)t32;
uintptr_t b17=t32; (void)b17;
uintptr_t t36=b17; (void)t36;
uintptr_t t37=(uintptr_t)(void *)&((struct g10 *)(void *)t36)->f0; (void)t37;
uintptr_t t38=b15; (void)t38;
struct g12 t39=(struct g12){1u,t38}; (void)t39;
struct g12 t35=*(struct g12 *)(void *)t37; *(struct g12 *)(void *)t37=t39; (void)t35;
struct g12 t29=t35; (void)t29;
struct g12 t28=t29; (void)t28;
struct g12 b18=t28; (void)b18;
uintptr_t t44=b15; (void)t44;
uintptr_t t46=t44; (void)t46;
uintptr_t b20=t46; (void)b20;
uintptr_t t50=b20; (void)t50;
uintptr_t t51=(uintptr_t)(void *)&((struct g10 *)(void *)t50)->f1; (void)t51;
uintptr_t t52=b8; (void)t52;
struct g12 t53=(struct g12){1u,t52}; (void)t53;
struct g12 t49=*(struct g12 *)(void *)t51; *(struct g12 *)(void *)t51=t53; (void)t49;
struct g12 t43=t49; (void)t43;
struct g12 t42=t43; (void)t42;
struct g12 b21=t42; (void)b21;
uintptr_t t59=b15; (void)t59;
uintptr_t t58=t59; (void)t58;
uintptr_t t57=t58; (void)t57;
uintptr_t t56=t57; (void)t56;
uintptr_t b23=t56; (void)b23;
uintptr_t t64=b23; (void)t64;
uintptr_t t63=t64; (void)t63;
uintptr_t b24=t63; (void)b24;
uintptr_t t68=b12; (void)t68;
uintptr_t t69=b24; (void)t69;
free((void *)t68);
((struct g10 *)(void *)t68)->f2=7;
uintptr_t t74=b8; (void)t74;
uintptr_t t73=t74; (void)t73;
uintptr_t t72=t73; (void)t72;
uintptr_t t71=t72; (void)t71;
uintptr_t b26=t71; (void)b26;
uintptr_t t79=b26; (void)t79;
uintptr_t t78=t79; (void)t78;
uintptr_t b27=t78; (void)b27;
uintptr_t t83=b5; (void)t83;
uintptr_t t84=b27; (void)t84;
free((void *)t83);
uint8_t t89=0; (void)t89;
}
}
return 0;}
