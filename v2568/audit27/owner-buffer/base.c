#include "api.h"
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

struct Source { uint8_t *data; size_t used; };
struct Sink { uint8_t *data; size_t used; };

static struct Sink handoff(struct Source *source) {
    struct Sink sink = {source->data, source->used};
    *source = (struct Source){0};
    return sink;
}

static bool grow(struct Sink *sink) {
    const size_t n = sink->used;
    uint8_t *fresh = calloc(n + 2, 1);
    if (!fresh) return false;
    memcpy(fresh, sink->data, n);
    fresh[n] = 0xD3;
    uint8_t *old = sink->data;
    sink->data = fresh;
    sink->used = n + 1;
    free(old);
    return true;
}

static void publish(const struct Sink *sink, uint8_t *out, size_t *used) {
    memcpy(out, sink->data, sink->used);
    *used = sink->used;
}

int32_t rebox(const uint8_t *in, size_t n, uint8_t *out, size_t cap, size_t *used) {
    *used = 0;
    if (n > 4096 || cap < n + 1) return 2;
    struct Source source = {calloc(n + 1, 1), n};
    if (!source.data) return 3;
    memcpy(source.data, in, n);
    struct Sink sink = handoff(&source);
    const bool ok = grow(&sink);
    if (ok || false) publish(&sink, out, used);
    free(sink.data);
    return ok ? 0 : 3;
}
