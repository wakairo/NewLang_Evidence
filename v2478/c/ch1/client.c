#include "../check.h"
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
    CHECK(a->next->payload == 2);
    CHECK(b->next->payload == 3);
    CHECK(c->prev->payload == 2);
    CHECK(b->prev->payload == 1);
    requeue(b, c, 5);
    CHECK(a->next->payload == 3);
    CHECK(c->next->payload == 5);
    CHECK(b->prev->payload == 3);
    CHECK(c->prev->payload == 1);
    CHECK((b->next ? b->next->payload : 0) == 0);
    unsigned char seen = evict(b);
    CHECK(seen == 5);
    free(b);
    CHECK(a->next->payload == 3);
    CHECK(c->prev->payload == 1);
    CHECK((c->next ? c->next->payload : 0) == 0);
    free(c);
    free(a);
}

int main(void)
{
    run();
    return 0;
}
