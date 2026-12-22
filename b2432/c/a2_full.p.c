#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
_Static_assert(SIZE_MAX==UINTMAX_C(18446744073709551615) && sizeof(size_t)==8 && _Alignof(size_t)==8, "usize layout");
struct g12 { unsigned tag; void * ptr; };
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
void * b1=(void *)trial3; (void)b1;
size_t t3=0; (void)t3;
size_t b2=t3; (void)b2;
void * t6=b1; (void)t6;
void * b3=t6; (void)b3;
void * b4=t6; (void)b4;
void * t10=b3; (void)t10;
void * b5=t10; (void)b5;
void * t14=b4; (void)t14;
void * t13=t14; (void)t13;
void * b6=t13; (void)b6;
void * t20=b6; (void)t20;
struct g12 t22=(struct g12){0u,0}; (void)t22;
struct g12 t24=(struct g12){0u,0}; (void)t24;
uint8_t t26=(uint8_t)UINTMAX_C(1); (void)t26;
struct g10 t21=(struct g10){.f0=t22,.f1=t24,.f2=t26,}; (void)t21;
void * t19=t20; *(struct g10 *)(void *)t20=t21; (void)t19;
void * t18=t19; (void)t18;
void * t17=t18; (void)t17;
void * b8=t17; (void)b8;
void *trial32=malloc(sizeof(struct g10));
if(!trial32){
void * t6=b8; (void)t6;
void * t5=t6; (void)t5;
void * t4=t5; (void)t4;
void * t3=t4; (void)t3;
void * b10=t3; (void)b10;
void * t11=b10; (void)t11;
void * t10=t11; (void)t10;
void * b11=t10; (void)b11;
void * t15=b5; (void)t15;
void * t16=b11; (void)t16;
free((void *)t15);
uint8_t t21=0; (void)t21;
}
else {
void * b9=(void *)trial32; (void)b9;
void * t3=b9; (void)t3;
void * b10=t3; (void)b10;
void * b11=t3; (void)b11;
void * t7=b10; (void)t7;
void * b12=t7; (void)b12;
void * t11=b11; (void)t11;
void * t10=t11; (void)t10;
void * b13=t10; (void)b13;
void * t17=b13; (void)t17;
struct g12 t19=(struct g12){0u,0}; (void)t19;
struct g12 t21=(struct g12){0u,0}; (void)t21;
uint8_t t23=(uint8_t)UINTMAX_C(2); (void)t23;
struct g10 t18=(struct g10){.f0=t19,.f1=t21,.f2=t23,}; (void)t18;
void * t16=t17; *(struct g10 *)(void *)t17=t18; (void)t16;
void * t15=t16; (void)t15;
void * t14=t15; (void)t14;
void * b15=t14; (void)b15;
void * t30=b8; (void)t30;
void * t32=t30; (void)t32;
void * b17=t32; (void)b17;
void * t36=b17; (void)t36;
void * t37=(void *)(void *)&((struct g10 *)(void *)t36)->f0; (void)t37;
void * t38=b15; (void)t38;
struct g12 t39=(struct g12){1u,t38}; (void)t39;
struct g12 t35=*(struct g12 *)(void *)t37; *(struct g12 *)(void *)t37=t39; (void)t35;
struct g12 t29=t35; (void)t29;
struct g12 t28=t29; (void)t28;
struct g12 b18=t28; (void)b18;
void * t44=b15; (void)t44;
void * t46=t44; (void)t46;
void * b20=t46; (void)b20;
void * t50=b20; (void)t50;
void * t51=(void *)(void *)&((struct g10 *)(void *)t50)->f1; (void)t51;
void * t52=b8; (void)t52;
struct g12 t53=(struct g12){1u,t52}; (void)t53;
struct g12 t49=*(struct g12 *)(void *)t51; *(struct g12 *)(void *)t51=t53; (void)t49;
struct g12 t43=t49; (void)t43;
struct g12 t42=t43; (void)t42;
struct g12 b21=t42; (void)b21;
void * t58=b8; (void)t58;
void * t60=t58; (void)t60;
void * b23=t60; (void)b23;
void * t63=b23; (void)t63;
void * t64=(void *)(void *)&((struct g10 *)(void *)t63)->f0; (void)t64;
struct g12 t65=*(struct g12 *)(void *)t64; (void)t65;
struct g12 t57=t65; (void)t57;
struct g12 t56=t57; (void)t56;
struct g12 b24=t56; (void)b24;
struct g12 t68=b24; (void)t68;
uint8_t t69;
if(t68.tag==0u){
uint8_t t2=(uint8_t)UINTMAX_C(0); (void)t2;
uint8_t t1=t2; (void)t1;
t69=t1;
}
if(t68.tag==1u){
void * b25=t68.ptr; (void)b25;
void * t4=b25; (void)t4;
void * t6=t4; (void)t6;
void * b27=t6; (void)b27;
void * t9=b27; (void)t9;
void * t10=(void *)(void *)&((struct g10 *)(void *)t9)->f2; (void)t10;
uint8_t t11=*(uint8_t *)(void *)t10; (void)t11;
uint8_t t3=t11; (void)t3;
uint8_t t2=t3; (void)t2;
uint8_t t1=t2; (void)t1;
t69=t1;
}
(void)t69;
uint8_t b25=t69; (void)b25;
uint8_t t72=b25; (void)t72;
uint8_t t73=(uint8_t)UINTMAX_C(2); (void)t73;
_Bool t74=t72 == t73; (void)t74;
if(!t74){fputs("NewLang: assertion failed\n",stderr);abort();}
void * t79=b15; (void)t79;
void * t81=t79; (void)t81;
void * b27=t81; (void)b27;
void * t84=b27; (void)t84;
void * t85=(void *)(void *)&((struct g10 *)(void *)t84)->f1; (void)t85;
struct g12 t86=*(struct g12 *)(void *)t85; (void)t86;
struct g12 t78=t86; (void)t78;
struct g12 t77=t78; (void)t77;
struct g12 b28=t77; (void)b28;
struct g12 t89=b28; (void)t89;
uint8_t t90;
if(t89.tag==0u){
uint8_t t2=(uint8_t)UINTMAX_C(0); (void)t2;
uint8_t t1=t2; (void)t1;
t90=t1;
}
if(t89.tag==1u){
void * b29=t89.ptr; (void)b29;
void * t4=b29; (void)t4;
void * t6=t4; (void)t6;
void * b31=t6; (void)b31;
void * t9=b31; (void)t9;
void * t10=(void *)(void *)&((struct g10 *)(void *)t9)->f2; (void)t10;
uint8_t t11=*(uint8_t *)(void *)t10; (void)t11;
uint8_t t3=t11; (void)t3;
uint8_t t2=t3; (void)t2;
uint8_t t1=t2; (void)t1;
t90=t1;
}
(void)t90;
uint8_t b29=t90; (void)b29;
uint8_t t93=b29; (void)t93;
uint8_t t94=(uint8_t)UINTMAX_C(1); (void)t94;
_Bool t95=t93 == t94; (void)t95;
if(!t95){fputs("NewLang: assertion failed\n",stderr);abort();}
void * t100=b8; (void)t100;
void * t102=t100; (void)t102;
void * b31=t102; (void)b31;
void * t106=b31; (void)t106;
void * t107=(void *)(void *)&((struct g10 *)(void *)t106)->f0; (void)t107;
struct g12 t108=(struct g12){0u,0}; (void)t108;
struct g12 t105=*(struct g12 *)(void *)t107; *(struct g12 *)(void *)t107=t108; (void)t105;
struct g12 t99=t105; (void)t99;
struct g12 t98=t99; (void)t98;
struct g12 b32=t98; (void)b32;
void * t113=b15; (void)t113;
void * t115=t113; (void)t115;
void * b34=t115; (void)b34;
void * t119=b34; (void)t119;
void * t120=(void *)(void *)&((struct g10 *)(void *)t119)->f1; (void)t120;
struct g12 t121=(struct g12){0u,0}; (void)t121;
struct g12 t118=*(struct g12 *)(void *)t120; *(struct g12 *)(void *)t120=t121; (void)t118;
struct g12 t112=t118; (void)t112;
struct g12 t111=t112; (void)t111;
struct g12 b35=t111; (void)b35;
void * t127=b15; (void)t127;
void * t126=t127; (void)t126;
void * t125=t126; (void)t125;
void * t124=t125; (void)t124;
void * b37=t124; (void)b37;
void * t132=b37; (void)t132;
void * t131=t132; (void)t131;
void * b38=t131; (void)b38;
void * t136=b12; (void)t136;
void * t137=b38; (void)t137;
free((void *)t136);
void * t142=b8; (void)t142;
void * t141=t142; (void)t141;
void * t140=t141; (void)t140;
void * t139=t140; (void)t139;
void * b40=t139; (void)b40;
void * t147=b40; (void)t147;
void * t146=t147; (void)t146;
void * b41=t146; (void)b41;
void * t151=b5; (void)t151;
void * t152=b41; (void)t152;
free((void *)t151);
uint8_t t157=0; (void)t157;
}
}
return 0;}
