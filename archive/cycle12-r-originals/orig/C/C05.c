#include "harness.h"
#include ENTRY_HEADER
int main(void) {
    uint8_t b[3] = {0, 0, 0}, out = 99; size_t head = 0, count = 0;
    EQ(ring_pop(b, 3, &head, &count, &out), false); EQ(out, 99);
    EQ(ring_push(b, 3, &head, &count, 10), true); EQ(ring_push(b, 3, &head, &count, 11), true);
    EQ(ring_push(b, 3, &head, &count, 12), true); EQ(ring_push(b, 3, &head, &count, 13), false); EQ(count, 3);
    EQ(ring_pop(b, 3, &head, &count, &out), true); EQ(out, 10); EQ(head, 1); EQ(count, 2);
    EQ(ring_push(b, 3, &head, &count, 13), true); EQ(b[0], 13); EQ(b[1], 11); EQ(b[2], 12); EQ(count, 3);
    EQ(ring_pop(b, 3, &head, &count, &out), true); EQ(out, 11);
    EQ(ring_pop(b, 3, &head, &count, &out), true); EQ(out, 12); EQ(head, 0);
    EQ(ring_pop(b, 3, &head, &count, &out), true); EQ(out, 13); EQ(head, 1); EQ(count, 0);
    head = 3; EQ(ring_push(b, 3, &head, &count, 1), false); EQ(ring_push(b, 0, &head, &count, 1), false);
    head = 0; count = 4; EQ(ring_pop(b, 3, &head, &count, &out), false); EQ(out, 13);
    count = SIZE_MAX; EQ(ring_push(b, 3, &head, &count, 1), false); EQ(b[0], 13);
    FINISH();
}
