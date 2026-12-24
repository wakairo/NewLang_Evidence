#include "check.h"
#include "list.h"
#include <stdlib.h>

static void run(void)
{
    Node *a = node_new(1);
    if (!a)
        return;
    Node *b = node_new(2);
    if (!b) {
        free(a);
        return;
    }
    Node *c = node_new(3);
    if (!c) {
        free(b);
        free(a);
        return;
    }
    insert_after(a, NULL);
    insert_after(c, a);
    insert_after(b, a);
    requeue(a, c, 4);
    CHECK((b->next ? b->next->payload : 0) == 3);
    CHECK((b->prev ? b->prev->payload : 0) == 0);
    CHECK((c->next ? c->next->payload : 0) == 4);
    CHECK((c->prev ? c->prev->payload : 0) == 2);
    CHECK((a->next ? a->next->payload : 0) == 0);
    CHECK((a->prev ? a->prev->payload : 0) == 3);
    CHECK(evict(b) == 2);
    free(b);
    CHECK((c->next ? c->next->payload : 0) == 4);
    CHECK((c->prev ? c->prev->payload : 0) == 0);
    CHECK((a->next ? a->next->payload : 0) == 0);
    CHECK((a->prev ? a->prev->payload : 0) == 3);
    free(c);
    free(a);
}

int main(void)
{
    run();
    return 0;
}
