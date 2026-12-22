/* 分割版。型付きのノード、隣同士の結線を1か所に集める。 */
#include <stddef.h>
typedef struct item { struct item *next, *prev; unsigned char payload; } Item;
static void join(Item *left, Item *right)
{
    if (left) left->next = right;
    if (right) right->prev = left;
}
static void insert_after(Item *e, Item *p)
{
    Item *after = p ? p->next : NULL;
    join(p, e);
    join(e, after);
}
static void unlink_item(Item *e)
{
#ifdef BUG_HALF_UNLINK
    if (e->prev) e->prev->next = e->next;
#else
    join(e->prev, e->next);
#endif
}
#define NODE Item
#define INSERT insert_after
#define REMOVE unlink_item
#include "t2_life.h"
