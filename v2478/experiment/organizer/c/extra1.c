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
    requeue(b, NULL, 7);
    CHECK((a->next ? a->next->payload : 0) == 3);
    CHECK((a->prev ? a->prev->payload : 0) == 0);
    CHECK((c->next ? c->next->payload : 0) == 0);
    CHECK((c->prev ? c->prev->payload : 0) == 1);
    CHECK((b->next ? b->next->payload : 0) == 0);
    CHECK((b->prev ? b->prev->payload : 0) == 0);
    CHECK(evict(b) == 7);
    free(b);
    CHECK((a->next ? a->next->payload : 0) == 3);
    CHECK((a->prev ? a->prev->payload : 0) == 0);
    CHECK((c->next ? c->next->payload : 0) == 0);
    CHECK((c->prev ? c->prev->payload : 0) == 1);
    free(c);
    free(a);
}

int main(void)
{
    run();
    return 0;
}
