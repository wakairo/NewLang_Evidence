#ifndef W06_STUB_H
#define W06_STUB_H
#include <stddef.h>
#include <stdint.h>

struct src {
    uint8_t data[5];
    size_t size;
    size_t used;
};

size_t src_read(struct src *s, uint8_t *into, size_t count);

#endif
