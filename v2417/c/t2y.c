/* Pank の t2y と同じ縮小版（片方向リンク・2ノード）。同じ条件の比較用に、縮小した後で追加した。 */
#include <assert.h>
#include <stdlib.h>
typedef struct item { struct item *next; unsigned char payload; } Item;
static Item *item_new(unsigned char payload)
{
    Item *n = malloc(sizeof *n);
    if (n) *n = (Item){.next = NULL, .payload = payload};
    return n;
}
int main(void)
{
    Item *a = item_new(1);
    if (!a) return 0;
    Item *b = item_new(2);
    if (!b) {
#ifndef BUG_LEAK_ON_FAILURE
        free(a);
#endif
        return 0;
    }
    a->next = b;
    assert(a->next->next == NULL);
#ifndef BUG_FREE_WITHOUT_REMOVE
    a->next = NULL;
#endif
#ifndef BUG_LEAK
    free(b);
#endif
#ifdef BUG_DOUBLE_FREE
    free(b);
#endif
#ifdef BUG_USE_REMOVED
    assert(b->next == NULL);
#endif
#ifdef BUG_FREE_WITHOUT_REMOVE
    assert(a->next->next == NULL);
#else
    assert(a->next == NULL);
#endif
    free(a);
    return 0;
}
