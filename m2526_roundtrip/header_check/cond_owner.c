/* Handwritten C: what a declaration such as
 *   extern type Item  released by item_free;
 *   fn list_add(l: ref<write,List>, it: Item) -> sum { Added, Full(Item) }  moved when result == 0;
 * could expand to. Not output of the Pank compiler. */
#include <stdlib.h>
struct item; struct list;
int list_add(struct list *l, struct item *it);           /* 0: list owns it. else: caller still owns it */
void item_free(struct item *);
struct add_result { unsigned char tag; struct item *back; };  /* 0 Added, 1 Full(Item) */
static struct add_result nl_list_add(struct list *l, struct item *it){
  int r = list_add(l, it);
  struct add_result o; if (r == 0) { o.tag = 0; o.back = 0; } else { o.tag = 1; o.back = it; } return o; }
int by_sum(struct list *l, struct item *it){
  struct add_result r = nl_list_add(l, it);
  switch (r.tag) { case 0: return 0; default: item_free(r.back); return -1; } }
int by_hand(struct list *l, struct item *it){ if (list_add(l, it) != 0) { item_free(it); return -1; } return 0; }
