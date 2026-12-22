#include <assert.h>
#include <stdlib.h>
/* T2 共通の利用者。契約: 3回の独立した確保、途中失敗、挿入、切離し、個別の解放。
 * NODE / INSERT / REMOVE を使う側が与える。BUG_* は対照だけで定義する。 */
static NODE *node_new(unsigned char payload)
{
    NODE *n = malloc(sizeof *n);
    if (n) *n = (NODE){.next = NULL, .prev = NULL, .payload = payload};
    return n;
}
int main(void)
{
    NODE *a = node_new(1);
    if (!a) return 0;
    NODE *b = node_new(2);
    if (!b) { free(a); return 0; }
    NODE *c = node_new(3);
    if (!c) {
        free(b);
#ifndef BUG_LEAK_ON_FAILURE
        free(a);
#endif
        return 0;
    }
    INSERT(a, NULL);
    INSERT(c, a);
    INSERT(b, a);
    assert(a->next == b && b->next == c && c->prev == b && b->prev == a);
#ifndef BUG_FREE_WITHOUT_REMOVE
    REMOVE(b);
#endif
#ifndef BUG_LEAK
    free(b);
#endif
#ifdef BUG_DOUBLE_FREE
    free(b);
#endif
#ifdef BUG_USE_REMOVED
    assert(b->payload == 2);
#endif
    assert(a->next->payload == 3);
    assert(c->prev->payload == 1);
    free(c);
    free(a);
    return 0;
}
