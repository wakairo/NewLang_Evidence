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
_Static_assert(SIZE_MAX==UINTMAX_C(18446744073709551615),"usize width");
#ifndef NL_SCALAR_BOOL_RESULT
#define NL_SCALAR_BOOL_RESULT(...) ((void)0)
#endif
#ifndef NL_SCALAR_IF_CONDITION
#define NL_SCALAR_IF_CONDITION(...) ((void)0)
#endif
#ifndef NL_SCALAR_IF_RESULT
#define NL_SCALAR_IF_RESULT(...) ((void)0)
#endif
int main(void) {
void *nl_heap_1 = malloc(24);
NL_HEAP_TRIAL(nl_heap_1,24,8);
if (nl_heap_1 == NULL) {
NL_HEAP_ARM(1);
}
if (nl_heap_1 != NULL) {
NL_HEAP_ARM(2);
nl_backing nl_b_2_1 = { {nl_heap_1}, {(unsigned char *)nl_heap_1,24} };
void *nl_heap_2 = malloc(24);
NL_HEAP_TRIAL(nl_heap_2,24,8);
if (nl_heap_2 == NULL) {
NL_HEAP_ARM(1);
nl_backing nl_v_3 = nl_b_2_1;
nl_b_2_1 = (nl_backing){0};
nl_allocation nl_b_3_2 = nl_v_3.allocation;
(void)nl_b_3_2;
nl_storage nl_b_3_3 = nl_v_3.raw;
(void)nl_b_3_3;
nl_v_3 = (nl_backing){0};
nl_allocation nl_v_4 = nl_b_3_2;
nl_b_3_2 = (nl_allocation){0};
nl_storage nl_v_5 = nl_b_3_3;
nl_b_3_3 = (nl_storage){0};
NL_HEAP_RELEASE(nl_v_4.handle,nl_v_5.bytes,nl_v_5.length);
free(nl_v_4.handle);
nl_v_4.handle=NULL;
nl_v_5.bytes=NULL;
(void)nl_v_5;
}
if (nl_heap_2 != NULL) {
NL_HEAP_ARM(2);
nl_backing nl_b_4_2 = { {nl_heap_2}, {(unsigned char *)nl_heap_2,24} };
size_t nl_v_6=(size_t)UINTMAX_C(1);
size_t nl_v_7=(size_t)UINTMAX_C(2);
uint8_t nl_v_8=(uint8_t)(nl_v_6< nl_v_7);
uint8_t nl_b_4_3 = nl_v_8;
(void)nl_b_4_3;
NL_NODE_BIND(4, 3, 4, &nl_b_4_3);
uint8_t nl_v_9 = nl_b_4_3;
if (nl_v_9) {
nl_backing nl_v_10 = nl_b_4_2;
nl_b_4_2 = (nl_backing){0};
nl_allocation nl_b_4_4 = nl_v_10.allocation;
(void)nl_b_4_4;
nl_storage nl_b_4_5 = nl_v_10.raw;
(void)nl_b_4_5;
nl_v_10 = (nl_backing){0};
nl_allocation nl_v_11 = nl_b_4_4;
nl_b_4_4 = (nl_allocation){0};
nl_storage nl_v_12 = nl_b_4_5;
nl_b_4_5 = (nl_storage){0};
NL_HEAP_RELEASE(nl_v_11.handle,nl_v_12.bytes,nl_v_12.length);
free(nl_v_11.handle);
nl_v_11.handle=NULL;
nl_v_12.bytes=NULL;
(void)nl_v_12;
nl_backing nl_v_13 = nl_b_2_1;
nl_b_2_1 = (nl_backing){0};
nl_backing nl_b_4_6 = nl_v_13;
nl_v_13 = (nl_backing){0};
nl_backing nl_v_14 = nl_b_4_6;
nl_b_4_6 = (nl_backing){0};
nl_backing nl_b_4_7 = nl_v_14;
nl_v_14 = (nl_backing){0};
nl_backing nl_v_15 = nl_b_4_7;
nl_b_4_7 = (nl_backing){0};
nl_allocation nl_b_4_8 = nl_v_15.allocation;
(void)nl_b_4_8;
nl_storage nl_b_4_9 = nl_v_15.raw;
(void)nl_b_4_9;
nl_v_15 = (nl_backing){0};
nl_allocation nl_v_16 = nl_b_4_8;
nl_b_4_8 = (nl_allocation){0};
nl_storage nl_v_17 = nl_b_4_9;
nl_b_4_9 = (nl_storage){0};
NL_HEAP_RELEASE(nl_v_16.handle,nl_v_17.bytes,nl_v_17.length);
free(nl_v_16.handle);
nl_v_16.handle=NULL;
nl_v_17.bytes=NULL;
(void)nl_v_17;
} else {
nl_backing nl_v_10 = nl_b_2_1;
nl_b_2_1 = (nl_backing){0};
nl_allocation nl_b_4_4 = nl_v_10.allocation;
(void)nl_b_4_4;
nl_storage nl_b_4_5 = nl_v_10.raw;
(void)nl_b_4_5;
nl_v_10 = (nl_backing){0};
nl_allocation nl_v_11 = nl_b_4_4;
nl_b_4_4 = (nl_allocation){0};
nl_storage nl_v_12 = nl_b_4_5;
nl_b_4_5 = (nl_storage){0};
NL_HEAP_RELEASE(nl_v_11.handle,nl_v_12.bytes,nl_v_12.length);
free(nl_v_11.handle);
nl_v_11.handle=NULL;
nl_v_12.bytes=NULL;
(void)nl_v_12;
nl_backing nl_v_13 = nl_b_4_2;
nl_b_4_2 = (nl_backing){0};
nl_backing nl_b_4_6 = nl_v_13;
nl_v_13 = (nl_backing){0};
nl_backing nl_v_14 = nl_b_4_6;
nl_b_4_6 = (nl_backing){0};
nl_backing nl_b_4_7 = nl_v_14;
nl_v_14 = (nl_backing){0};
nl_backing nl_v_15 = nl_b_4_7;
nl_b_4_7 = (nl_backing){0};
nl_allocation nl_b_4_8 = nl_v_15.allocation;
(void)nl_b_4_8;
nl_storage nl_b_4_9 = nl_v_15.raw;
(void)nl_b_4_9;
nl_v_15 = (nl_backing){0};
nl_allocation nl_v_16 = nl_b_4_8;
nl_b_4_8 = (nl_allocation){0};
nl_storage nl_v_17 = nl_b_4_9;
nl_b_4_9 = (nl_storage){0};
NL_HEAP_RELEASE(nl_v_16.handle,nl_v_17.bytes,nl_v_17.length);
free(nl_v_16.handle);
nl_v_16.handle=NULL;
nl_v_17.bytes=NULL;
(void)nl_v_17;
}
}
}
NL_HEAP_FINISH();
return 0;
}
