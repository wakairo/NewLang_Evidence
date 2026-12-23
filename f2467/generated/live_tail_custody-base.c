#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
/* Bounded Checked-C representation, not a NewLang ABI. */
#include <stdint.h>
#include <stddef.h>
#include <stdlib.h>
#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
typedef struct nl_node nl_node;
typedef struct { unsigned tag; const nl_node *ptr; } nl_node_option;
struct nl_node { nl_node_option f0; uint8_t f1; };
#ifdef NEWLANG_NODE_OBSERVER
#include NEWLANG_NODE_OBSERVER
#else
#define NL_NODE_BIND(...) ((void)0)
#define NL_NODE_REPLACE(...) ((void)0)
#define NL_NODE_ARM(...) ((void)0)
#define NL_NODE_RELOAN(...) ((void)0)
#define NL_NODE_FINISH() ((void)0)
#endif
_Static_assert(sizeof(nl_node)==24 && _Alignof(nl_node)==8, "checked H target layout");
_Static_assert(sizeof(void*)==8 && offsetof(nl_node,f0)==0 && offsetof(nl_node,f1)==16, "private member plan");
_Static_assert(sizeof(nl_node_option)==16 && _Alignof(nl_node_option)==8 && _Generic(((nl_node *)0)->f0,nl_node_option:1,default:0) && _Generic(((nl_node *)0)->f1,uint8_t:1,default:0) && _Generic(((nl_node_option *)0)->ptr,const nl_node *:1,default:0), "private member types");
typedef struct {void *handle;} nl_allocation;
typedef struct {unsigned char *bytes;size_t length;} nl_storage;
typedef struct {unsigned char *bytes;size_t length;} nl_slot;
typedef struct {size_t token;} nl_domain;
typedef struct {const nl_node *ptr;nl_allocation allocation;nl_domain domain;} nl_live_tail;
typedef struct {unsigned tag;nl_live_tail packet;} nl_custody;
typedef struct {nl_allocation allocation;nl_storage raw;} nl_backing;
#ifdef NEWLANG_HEAP_OBSERVER
#include NEWLANG_HEAP_OBSERVER
#else
#define NL_HEAP_TRIAL(...) ((void)0)
#define NL_HEAP_ARM(...) ((void)0)
#define NL_HEAP_DOMAIN(...) ((void)0)
#define NL_HEAP_SLOT(...) ((void)0)
#define NL_HEAP_INITIALIZE(...) ((void)0)
#define NL_HEAP_RELOAN(...) ((void)0)
#define NL_HEAP_ROOT(...) ((void)0)
#define NL_HEAP_FIELD(...) ((void)0)
#define NL_HEAP_COPY(...) ((void)0)
#define NL_HEAP_CHANGE(...) ((void)0)
#define NL_HEAP_SCOPE_END(...) ((void)0)
#define NL_HEAP_END(...) ((void)0)
#define NL_HEAP_RAW(...) ((void)0)
#define NL_HEAP_FINALIZE(...) ((void)0)
#define NL_HEAP_RELEASE(...) ((void)0)
#define NL_HEAP_FINISH() ((void)0)
#define NL_HEAP_HANDOFF(...) ((void)0)
#define NL_HEAP_RECEIVER_ENTER(...) ((void)0)
#define NL_HEAP_RECEIVER_EXIT() ((void)0)
#define NL_HEAP_RETURNED(...) ((void)0)
#define NL_LIVE_SEND(...) ((void)0)
#define NL_LIVE_ENTER(...) ((void)0)
#define NL_LIVE_RETURN(...) ((void)0)
#define NL_LIVE_RECEIVE(...) ((void)0)
#endif
#ifndef NL_CUSTODY_ENTER
#define NL_CUSTODY_ENTER(...) ((void)0)
#define NL_CUSTODY_STORED(...) ((void)0)
#define NL_CUSTODY_RETURNED(...) ((void)0)
#define NL_CUSTODY_EXTRACT(...) ((void)0)
#define NL_CUSTODY_NONE(...) ((void)0)
#define NL_CUSTODY_POLICY(...) ((void)0)
#define NL_CUSTODY_LOAN(...) ((void)0)
#endif
static void nl_owner_12_16(const nl_node *nl_b_16_40,nl_allocation nl_b_16_41,nl_domain nl_b_16_42) {
NL_HEAP_RECEIVER_ENTER(nl_b_16_40,nl_b_16_41.handle,nl_b_16_42.token,16,40,41,42,&nl_b_16_41,&nl_b_16_42);
{ const nl_domain *nl_b_17_43 = &nl_b_16_42;
(void)nl_b_17_43;
const nl_node * nl_v_80 = nl_b_16_40;
const nl_domain * nl_v_81 = nl_b_17_43;
const nl_node * nl_v_82 = nl_v_80;
NL_HEAP_ROOT(nl_v_82,nl_v_81->token,0,16,19,7);
(void)nl_v_81;
const nl_node * nl_b_17_44 = nl_v_82;
(void)nl_b_17_44;
NL_NODE_BIND(17, 44, 4, &nl_b_17_44);
NL_HEAP_SCOPE_END(7);
}
nl_slot nl_v_83;
{ const nl_domain *nl_b_18_45 = &nl_b_16_42;
(void)nl_b_18_45;
const nl_node * nl_v_84 = nl_b_16_40;
NL_HEAP_END(nl_v_84,nl_b_18_45->token);
nl_slot nl_v_85 = {(unsigned char *)nl_v_84,24};
nl_v_83 = nl_v_85;
}
nl_slot nl_b_16_46 = nl_v_83;
(void)nl_b_16_46;
NL_NODE_BIND(16, 46, 4, &nl_b_16_46);
nl_slot nl_v_86 = nl_b_16_46;
nl_b_16_46 = (nl_slot){0};
nl_storage nl_v_87 = {nl_v_86.bytes,nl_v_86.length};
NL_HEAP_RAW(nl_v_87.bytes,nl_v_87.length);
nl_storage nl_b_16_47 = nl_v_87;
(void)nl_b_16_47;
NL_NODE_BIND(16, 47, 4, &nl_b_16_47);
nl_domain nl_v_88 = nl_b_16_42;
nl_b_16_42 = (nl_domain){0};
NL_HEAP_FINALIZE(nl_v_88.token);
(void)nl_v_88;
nl_allocation nl_v_89 = nl_b_16_41;
nl_b_16_41 = (nl_allocation){0};
nl_storage nl_v_90 = nl_b_16_47;
nl_b_16_47 = (nl_storage){0};
NL_HEAP_RELEASE(nl_v_89.handle,nl_v_90.bytes,nl_v_90.length);
free(nl_v_89.handle);
nl_v_89.handle=NULL;
nl_v_90.bytes=NULL;
(void)nl_v_90;
NL_HEAP_RECEIVER_EXIT();
}
static void nl_owner_12_21(const nl_node *nl_b_21_34,nl_allocation nl_b_21_35,nl_domain nl_b_21_36) {
NL_HEAP_RECEIVER_ENTER(nl_b_21_34,nl_b_21_35.handle,nl_b_21_36.token,21,34,35,36,&nl_b_21_35,&nl_b_21_36);
{ const nl_domain *nl_b_22_37 = &nl_b_21_36;
(void)nl_b_22_37;
const nl_node * nl_v_104 = nl_b_21_34;
const nl_domain * nl_v_105 = nl_b_22_37;
const nl_node * nl_v_106 = nl_v_104;
NL_HEAP_ROOT(nl_v_106,nl_v_105->token,0,16,19,5);
(void)nl_v_105;
const nl_node * nl_b_22_38 = nl_v_106;
(void)nl_b_22_38;
NL_NODE_BIND(22, 38, 4, &nl_b_22_38);
NL_HEAP_SCOPE_END(5);
}
nl_slot nl_v_107;
{ const nl_domain *nl_b_23_39 = &nl_b_21_36;
(void)nl_b_23_39;
const nl_node * nl_v_108 = nl_b_21_34;
NL_HEAP_END(nl_v_108,nl_b_23_39->token);
nl_slot nl_v_109 = {(unsigned char *)nl_v_108,24};
nl_v_107 = nl_v_109;
}
nl_slot nl_b_21_40 = nl_v_107;
(void)nl_b_21_40;
NL_NODE_BIND(21, 40, 4, &nl_b_21_40);
nl_slot nl_v_110 = nl_b_21_40;
nl_b_21_40 = (nl_slot){0};
nl_storage nl_v_111 = {nl_v_110.bytes,nl_v_110.length};
NL_HEAP_RAW(nl_v_111.bytes,nl_v_111.length);
nl_storage nl_b_21_41 = nl_v_111;
(void)nl_b_21_41;
NL_NODE_BIND(21, 41, 4, &nl_b_21_41);
nl_domain nl_v_112 = nl_b_21_36;
nl_b_21_36 = (nl_domain){0};
NL_HEAP_FINALIZE(nl_v_112.token);
(void)nl_v_112;
nl_allocation nl_v_113 = nl_b_21_35;
nl_b_21_35 = (nl_allocation){0};
nl_storage nl_v_114 = nl_b_21_41;
nl_b_21_41 = (nl_storage){0};
NL_HEAP_RELEASE(nl_v_113.handle,nl_v_114.bytes,nl_v_114.length);
free(nl_v_113.handle);
nl_v_113.handle=NULL;
nl_v_114.bytes=NULL;
(void)nl_v_114;
NL_HEAP_RECEIVER_EXIT();
}
static void nl_recipient_13(nl_custody *nl_b_13_31,nl_live_tail nl_b_13_32) {
NL_CUSTODY_ENTER(nl_b_13_31,nl_b_13_32);
nl_custody * nl_v_66 = nl_b_13_31;
nl_live_tail nl_v_68 = nl_b_13_32;
nl_b_13_32 = (nl_live_tail){0};
nl_custody nl_v_67 = {1,nl_v_68};
nl_custody nl_v_69 = *nl_v_66;
*nl_v_66 = nl_v_67;
nl_custody nl_b_13_33 = nl_v_69;
(void)nl_b_13_33;
NL_NODE_BIND(13, 33, 4, &nl_b_13_33);
nl_custody nl_v_70 = nl_b_13_33;
nl_b_13_33 = (nl_custody){0};
NL_CUSTODY_NONE(1,nl_v_70);
(void)nl_v_70;
NL_CUSTODY_STORED(nl_b_13_31,&nl_b_13_32);
}
static nl_live_tail nl_producer_10(nl_node_option * nl_b_10_22,const nl_node * nl_b_10_23,nl_allocation nl_b_10_24,nl_domain nl_b_10_25) {
NL_LIVE_ENTER(nl_b_10_22,nl_b_10_23,nl_b_10_24.handle,nl_b_10_25.token);
nl_node_option * nl_v_53 = nl_b_10_22;
nl_node_option nl_v_54 = { 0, NULL };
nl_node_option nl_v_55 = *nl_v_53;
*nl_v_53 = nl_v_54;
NL_HEAP_CHANGE(nl_v_53,&nl_v_55,2);
nl_node_option nl_b_10_26 = nl_v_55;
(void)nl_b_10_26;
NL_NODE_BIND(10, 26, 3, &nl_b_10_26);
const nl_node * nl_v_56 = nl_b_10_23;
nl_allocation nl_v_57 = nl_b_10_24;
nl_b_10_24 = (nl_allocation){0};
nl_domain nl_v_58 = nl_b_10_25;
nl_b_10_25 = (nl_domain){0};
nl_live_tail nl_v_59 = {nl_v_56,nl_v_57,nl_v_58};
NL_LIVE_RETURN(nl_v_59);
return nl_v_59;
}
int main(void) {
void *nl_heap_1 = malloc(24);
NL_HEAP_TRIAL(nl_heap_1,24,8);
if (nl_heap_1 == NULL) {
NL_HEAP_ARM(1);
}
if (nl_heap_1 != NULL) {
NL_HEAP_ARM(2);
nl_backing nl_b_2_1 = { {nl_heap_1}, {(unsigned char *)nl_heap_1,24} };
nl_backing nl_v_2 = nl_b_2_1;
nl_b_2_1 = (nl_backing){0};
nl_allocation nl_b_2_2 = nl_v_2.allocation;
(void)nl_b_2_2;
nl_storage nl_b_2_3 = nl_v_2.raw;
(void)nl_b_2_3;
nl_v_2 = (nl_backing){0};
nl_allocation nl_v_3 = nl_b_2_2;
nl_b_2_2 = (nl_allocation){0};
nl_allocation nl_b_2_4 = nl_v_3;
(void)nl_b_2_4;
NL_NODE_BIND(2, 4, 4, &nl_b_2_4);
nl_storage nl_v_4 = nl_b_2_3;
nl_b_2_3 = (nl_storage){0};
nl_slot nl_v_5 = {nl_v_4.bytes,nl_v_4.length};
NL_HEAP_SLOT(nl_v_5.bytes,nl_v_5.length);
nl_slot nl_b_2_5 = nl_v_5;
(void)nl_b_2_5;
NL_NODE_BIND(2, 5, 4, &nl_b_2_5);
nl_domain nl_v_6 = {1};
NL_HEAP_DOMAIN(nl_v_6.token);
nl_domain nl_b_2_6 = nl_v_6;
(void)nl_b_2_6;
NL_NODE_BIND(2, 6, 4, &nl_b_2_6);
const nl_node * nl_v_7;
{ const nl_domain *nl_b_3_7 = &nl_b_2_6;
(void)nl_b_3_7;
nl_slot nl_v_8 = nl_b_2_5;
nl_b_2_5 = (nl_slot){0};
nl_node_option nl_v_9 = { 0, NULL };
uint8_t nl_v_10 = 1;
nl_node nl_v_11 = { nl_v_9, nl_v_10 };
const nl_domain * nl_v_12 = nl_b_3_7;
*(nl_node *)nl_v_8.bytes = nl_v_11;
const nl_node *nl_v_13 = (nl_node *)nl_v_8.bytes;
NL_HEAP_INITIALIZE(nl_v_13,nl_v_12->token);
(void)nl_v_12;
nl_v_7 = nl_v_13;
}
const nl_node * const nl_b_2_8 = nl_v_7;
(void)nl_b_2_8;
NL_NODE_BIND(2, 8, 2, &nl_b_2_8);
void *nl_heap_14 = malloc(24);
NL_HEAP_TRIAL(nl_heap_14,24,8);
if (nl_heap_14 == NULL) {
NL_HEAP_ARM(1);
nl_slot nl_v_15;
{ const nl_domain *nl_b_5_9 = &nl_b_2_6;
(void)nl_b_5_9;
const nl_node * nl_v_16 = nl_b_2_8;
NL_HEAP_END(nl_v_16,nl_b_5_9->token);
nl_slot nl_v_17 = {(unsigned char *)nl_v_16,24};
nl_v_15 = nl_v_17;
}
nl_slot nl_b_4_10 = nl_v_15;
(void)nl_b_4_10;
NL_NODE_BIND(4, 10, 4, &nl_b_4_10);
nl_slot nl_v_18 = nl_b_4_10;
nl_b_4_10 = (nl_slot){0};
nl_storage nl_v_19 = {nl_v_18.bytes,nl_v_18.length};
NL_HEAP_RAW(nl_v_19.bytes,nl_v_19.length);
nl_storage nl_b_4_11 = nl_v_19;
(void)nl_b_4_11;
NL_NODE_BIND(4, 11, 4, &nl_b_4_11);
nl_domain nl_v_20 = nl_b_2_6;
nl_b_2_6 = (nl_domain){0};
NL_HEAP_FINALIZE(nl_v_20.token);
(void)nl_v_20;
nl_allocation nl_v_21 = nl_b_2_4;
nl_b_2_4 = (nl_allocation){0};
nl_storage nl_v_22 = nl_b_4_11;
nl_b_4_11 = (nl_storage){0};
NL_HEAP_RELEASE(nl_v_21.handle,nl_v_22.bytes,nl_v_22.length);
free(nl_v_21.handle);
nl_v_21.handle=NULL;
nl_v_22.bytes=NULL;
(void)nl_v_22;
}
if (nl_heap_14 != NULL) {
NL_HEAP_ARM(2);
nl_backing nl_b_6_9 = { {nl_heap_14}, {(unsigned char *)nl_heap_14,24} };
nl_backing nl_v_23 = nl_b_6_9;
nl_b_6_9 = (nl_backing){0};
nl_allocation nl_b_6_10 = nl_v_23.allocation;
(void)nl_b_6_10;
nl_storage nl_b_6_11 = nl_v_23.raw;
(void)nl_b_6_11;
nl_v_23 = (nl_backing){0};
nl_allocation nl_v_24 = nl_b_6_10;
nl_b_6_10 = (nl_allocation){0};
nl_allocation nl_b_6_12 = nl_v_24;
(void)nl_b_6_12;
NL_NODE_BIND(6, 12, 4, &nl_b_6_12);
nl_storage nl_v_25 = nl_b_6_11;
nl_b_6_11 = (nl_storage){0};
nl_slot nl_v_26 = {nl_v_25.bytes,nl_v_25.length};
NL_HEAP_SLOT(nl_v_26.bytes,nl_v_26.length);
nl_slot nl_b_6_13 = nl_v_26;
(void)nl_b_6_13;
NL_NODE_BIND(6, 13, 4, &nl_b_6_13);
nl_domain nl_v_27 = {2};
NL_HEAP_DOMAIN(nl_v_27.token);
nl_domain nl_b_6_14 = nl_v_27;
(void)nl_b_6_14;
NL_NODE_BIND(6, 14, 4, &nl_b_6_14);
const nl_node * nl_v_28;
{ const nl_domain *nl_b_7_15 = &nl_b_6_14;
(void)nl_b_7_15;
nl_slot nl_v_29 = nl_b_6_13;
nl_b_6_13 = (nl_slot){0};
nl_node_option nl_v_30 = { 0, NULL };
uint8_t nl_v_31 = 2;
nl_node nl_v_32 = { nl_v_30, nl_v_31 };
const nl_domain * nl_v_33 = nl_b_7_15;
*(nl_node *)nl_v_29.bytes = nl_v_32;
const nl_node *nl_v_34 = (nl_node *)nl_v_29.bytes;
NL_HEAP_INITIALIZE(nl_v_34,nl_v_33->token);
(void)nl_v_33;
nl_v_28 = nl_v_34;
}
const nl_node * const nl_b_6_16 = nl_v_28;
(void)nl_b_6_16;
NL_NODE_BIND(6, 16, 2, &nl_b_6_16);
nl_node_option nl_v_35;
{ const nl_domain *nl_b_8_17 = &nl_b_2_6;
(void)nl_b_8_17;
const nl_node * nl_v_36 = nl_b_2_8;
const nl_domain * nl_v_37 = nl_b_8_17;
nl_node * nl_v_38 = (nl_node *)nl_v_36;
NL_HEAP_ROOT(nl_v_38,nl_v_37->token,1,5,8,3);
(void)nl_v_37;
nl_node * nl_b_8_18 = nl_v_38;
(void)nl_b_8_18;
NL_NODE_BIND(8, 18, 4, &nl_b_8_18);
nl_node * nl_v_39 = nl_b_8_18;
nl_node_option * nl_v_40 = &nl_v_39->f0;
NL_HEAP_FIELD(nl_v_39,nl_v_40,1,10,0,9,9,3);
const nl_node * nl_v_41 = nl_b_6_16;
nl_node_option nl_v_42 = { 1, nl_v_41 };
nl_node_option nl_v_43 = *nl_v_40;
*nl_v_40 = nl_v_42;
NL_HEAP_CHANGE(nl_v_40,&nl_v_43,1);
nl_v_35 = nl_v_43;
NL_HEAP_SCOPE_END(3);
}
nl_node_option nl_b_6_19 = nl_v_35;
(void)nl_b_6_19;
NL_NODE_BIND(6, 19, 3, &nl_b_6_19);
nl_live_tail nl_v_44;
{ const nl_domain *nl_b_9_20 = &nl_b_2_6;
(void)nl_b_9_20;
const nl_node * nl_v_45 = nl_b_2_8;
const nl_domain * nl_v_46 = nl_b_9_20;
nl_node * nl_v_47 = (nl_node *)nl_v_45;
NL_HEAP_ROOT(nl_v_47,nl_v_46->token,1,5,8,4);
(void)nl_v_46;
nl_node * nl_b_9_21 = nl_v_47;
(void)nl_b_9_21;
NL_NODE_BIND(9, 21, 4, &nl_b_9_21);
nl_node * nl_v_48 = nl_b_9_21;
nl_node_option * nl_v_49 = &nl_v_48->f0;
NL_HEAP_FIELD(nl_v_48,nl_v_49,1,10,0,9,9,4);
const nl_node * nl_v_50 = nl_b_6_16;
nl_allocation nl_v_51 = nl_b_6_12;
nl_b_6_12 = (nl_allocation){0};
nl_domain nl_v_52 = nl_b_6_14;
nl_b_6_14 = (nl_domain){0};
NL_LIVE_SEND(nl_v_50,nl_v_51.handle,nl_v_52.token,&nl_b_6_12,&nl_b_6_14);
nl_live_tail nl_v_60 = nl_producer_10(nl_v_49,nl_v_50,nl_v_51,nl_v_52);
NL_LIVE_RECEIVE(nl_v_60,&nl_b_6_12,&nl_b_6_14);
nl_v_44 = nl_v_60;
NL_HEAP_SCOPE_END(4);
}
nl_live_tail nl_b_6_27 = nl_v_44;
nl_v_44 = (nl_live_tail){0};
nl_custody nl_v_61 = {0};
nl_custody nl_b_6_28 = nl_v_61;
(void)nl_b_6_28;
NL_NODE_BIND(6, 28, 4, &nl_b_6_28);
nl_node_option nl_v_62 = { 0, NULL };
nl_node_option nl_b_6_29 = nl_v_62;
(void)nl_b_6_29;
NL_NODE_BIND(6, 29, 3, &nl_b_6_29);
nl_node_option nl_v_63 = nl_b_6_29;
switch (nl_v_63.tag) {
case 0: {
NL_CUSTODY_POLICY(1);
NL_NODE_ARM(1, nl_v_63.ptr);
{ nl_custody *nl_b_12_30 = &nl_b_6_28;
NL_CUSTODY_LOAN(nl_b_12_30,5,1);
nl_custody * nl_v_64 = nl_b_12_30;
nl_live_tail nl_v_65 = nl_b_6_27;
nl_b_6_27 = (nl_live_tail){0};
nl_recipient_13(nl_v_64,nl_v_65);
NL_CUSTODY_RETURNED(nl_v_64,&nl_b_6_27);
NL_CUSTODY_LOAN(nl_b_12_30,5,0);
}
nl_custody nl_v_71;
{ nl_custody *nl_b_15_34 = &nl_b_6_28;
NL_CUSTODY_LOAN(nl_b_15_34,6,1);
nl_custody * nl_v_72 = nl_b_15_34;
nl_custody nl_v_73 = {0};
nl_custody nl_v_74 = *nl_v_72;
*nl_v_72 = nl_v_73;
NL_CUSTODY_EXTRACT(nl_v_72,nl_v_74);
nl_v_71 = nl_v_74;
NL_CUSTODY_LOAN(nl_b_15_34,6,0);
}
nl_custody nl_b_14_35 = nl_v_71;
(void)nl_b_14_35;
NL_NODE_BIND(14, 35, 4, &nl_b_14_35);
nl_custody nl_v_75 = nl_b_14_35;
nl_b_14_35 = (nl_custody){0};
if(nl_v_75.tag == 1) {
nl_live_tail nl_b_14_36 = nl_v_75.packet;
nl_v_75.packet = (nl_live_tail){0};
nl_live_tail nl_v_76 = nl_b_14_36;
nl_b_14_36 = (nl_live_tail){0};
const nl_node * nl_b_14_37 = nl_v_76.ptr;
(void)nl_b_14_37;
nl_allocation nl_b_14_38 = nl_v_76.allocation;
(void)nl_b_14_38;
nl_domain nl_b_14_39 = nl_v_76.domain;
(void)nl_b_14_39;
nl_v_76 = (nl_live_tail){0};
const nl_node * nl_v_77 = nl_b_14_37;
nl_allocation nl_v_78 = nl_b_14_38;
nl_b_14_38 = (nl_allocation){0};
nl_domain nl_v_79 = nl_b_14_39;
nl_b_14_39 = (nl_domain){0};
NL_HEAP_HANDOFF(nl_v_77,nl_v_78.handle,nl_v_79.token,&nl_b_14_38,&nl_b_14_39);
nl_owner_12_16(nl_v_77,nl_v_78,nl_v_79);
NL_HEAP_RETURNED(&nl_b_14_38,&nl_b_14_39);
}
nl_custody nl_v_91 = nl_b_6_28;
nl_b_6_28 = (nl_custody){0};
NL_CUSTODY_NONE(2,nl_v_91);
(void)nl_v_91;
nl_slot nl_v_92;
{ const nl_domain *nl_b_19_48 = &nl_b_2_6;
(void)nl_b_19_48;
const nl_node * nl_v_93 = nl_b_2_8;
NL_HEAP_END(nl_v_93,nl_b_19_48->token);
nl_slot nl_v_94 = {(unsigned char *)nl_v_93,24};
nl_v_92 = nl_v_94;
}
nl_slot nl_b_14_49 = nl_v_92;
(void)nl_b_14_49;
NL_NODE_BIND(14, 49, 4, &nl_b_14_49);
nl_slot nl_v_95 = nl_b_14_49;
nl_b_14_49 = (nl_slot){0};
nl_storage nl_v_96 = {nl_v_95.bytes,nl_v_95.length};
NL_HEAP_RAW(nl_v_96.bytes,nl_v_96.length);
nl_storage nl_b_14_50 = nl_v_96;
(void)nl_b_14_50;
NL_NODE_BIND(14, 50, 4, &nl_b_14_50);
nl_domain nl_v_97 = nl_b_2_6;
nl_b_2_6 = (nl_domain){0};
NL_HEAP_FINALIZE(nl_v_97.token);
(void)nl_v_97;
nl_allocation nl_v_98 = nl_b_2_4;
nl_b_2_4 = (nl_allocation){0};
nl_storage nl_v_99 = nl_b_14_50;
nl_b_14_50 = (nl_storage){0};
NL_HEAP_RELEASE(nl_v_98.handle,nl_v_99.bytes,nl_v_99.length);
free(nl_v_98.handle);
nl_v_98.handle=NULL;
nl_v_99.bytes=NULL;
(void)nl_v_99;
break; }
case 1: {
NL_CUSTODY_POLICY(2);
const nl_node *const nl_b_20_30 = nl_v_63.ptr;
NL_NODE_ARM(2, nl_b_20_30);
(void)nl_b_20_30;
nl_live_tail nl_v_100 = nl_b_6_27;
nl_b_6_27 = (nl_live_tail){0};
const nl_node * nl_b_20_31 = nl_v_100.ptr;
(void)nl_b_20_31;
nl_allocation nl_b_20_32 = nl_v_100.allocation;
(void)nl_b_20_32;
nl_domain nl_b_20_33 = nl_v_100.domain;
(void)nl_b_20_33;
nl_v_100 = (nl_live_tail){0};
const nl_node * nl_v_101 = nl_b_20_31;
nl_allocation nl_v_102 = nl_b_20_32;
nl_b_20_32 = (nl_allocation){0};
nl_domain nl_v_103 = nl_b_20_33;
nl_b_20_33 = (nl_domain){0};
NL_HEAP_HANDOFF(nl_v_101,nl_v_102.handle,nl_v_103.token,&nl_b_20_32,&nl_b_20_33);
nl_owner_12_21(nl_v_101,nl_v_102,nl_v_103);
NL_HEAP_RETURNED(&nl_b_20_32,&nl_b_20_33);
nl_custody nl_v_115;
{ nl_custody *nl_b_25_42 = &nl_b_6_28;
NL_CUSTODY_LOAN(nl_b_25_42,8,1);
nl_custody * nl_v_116 = nl_b_25_42;
nl_custody nl_v_117 = {0};
nl_custody nl_v_118 = *nl_v_116;
*nl_v_116 = nl_v_117;
NL_CUSTODY_EXTRACT(nl_v_116,nl_v_118);
nl_v_115 = nl_v_118;
NL_CUSTODY_LOAN(nl_b_25_42,8,0);
}
nl_custody nl_b_24_43 = nl_v_115;
(void)nl_b_24_43;
NL_NODE_BIND(24, 43, 4, &nl_b_24_43);
nl_custody nl_v_119 = nl_b_24_43;
nl_b_24_43 = (nl_custody){0};
if(nl_v_119.tag == 0) {
}
nl_custody nl_v_120 = nl_b_6_28;
nl_b_6_28 = (nl_custody){0};
NL_CUSTODY_NONE(2,nl_v_120);
(void)nl_v_120;
nl_slot nl_v_121;
{ const nl_domain *nl_b_26_44 = &nl_b_2_6;
(void)nl_b_26_44;
const nl_node * nl_v_122 = nl_b_2_8;
NL_HEAP_END(nl_v_122,nl_b_26_44->token);
nl_slot nl_v_123 = {(unsigned char *)nl_v_122,24};
nl_v_121 = nl_v_123;
}
nl_slot nl_b_24_45 = nl_v_121;
(void)nl_b_24_45;
NL_NODE_BIND(24, 45, 4, &nl_b_24_45);
nl_slot nl_v_124 = nl_b_24_45;
nl_b_24_45 = (nl_slot){0};
nl_storage nl_v_125 = {nl_v_124.bytes,nl_v_124.length};
NL_HEAP_RAW(nl_v_125.bytes,nl_v_125.length);
nl_storage nl_b_24_46 = nl_v_125;
(void)nl_b_24_46;
NL_NODE_BIND(24, 46, 4, &nl_b_24_46);
nl_domain nl_v_126 = nl_b_2_6;
nl_b_2_6 = (nl_domain){0};
NL_HEAP_FINALIZE(nl_v_126.token);
(void)nl_v_126;
nl_allocation nl_v_127 = nl_b_2_4;
nl_b_2_4 = (nl_allocation){0};
nl_storage nl_v_128 = nl_b_24_46;
nl_b_24_46 = (nl_storage){0};
NL_HEAP_RELEASE(nl_v_127.handle,nl_v_128.bytes,nl_v_128.length);
free(nl_v_127.handle);
nl_v_127.handle=NULL;
nl_v_128.bytes=NULL;
(void)nl_v_128;
break; }
}
}
}
NL_HEAP_FINISH();
return 0;
}
