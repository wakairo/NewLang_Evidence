#include "run.h"
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

enum { SIZE = 2 };

/* A tag: `size` bytes of the input at `at`, added `times` times; 0: taken away.
   `next` is the next tag with the same hash, counted from 1; 0 is the end. */
struct item { const uint8_t *at; size_t size, times, next; };
struct shelf { struct item *items; size_t *heads; size_t count, slots; };

static size_t get(const uint8_t *p) {
    size_t v = 0;

    for (int i = 0; i < SIZE; i++) v = v * 256 + p[i];
    return v;
}

static void put(uint8_t *p, size_t v, int size) {

    for (int i = 0; i < size; i++)
        p[i] = (uint8_t)(v >> 8 * (size - 1 - i)); /* wanted: only the low byte */
}

static size_t *slot_of(struct shelf *s, const uint8_t *at, size_t size) {
    size_t h = 5381;

    for (size_t i = 0; i < size; i++)
        h = h * 33 + at[i]; /* wanted: the hash may wrap */
    return &s->heads[h % s->slots];
}

/* Unlinks the tags that were taken away. */

static struct item *find(struct shelf *s, size_t *link, const uint8_t *at, size_t size) {

    while (*link) {

        struct item *it = &s->items[*link - 1];
        if (!it->times) { *link = it->next; continue; }
        if (it->size == size && !memcmp(it->at, at, size)) return it;
        link = &it->next;
    }
    return NULL;
}

/* Returns the tag; it stays valid, because `items` never moves. */
static struct item *add(struct shelf *s, const uint8_t *at, size_t size) {
    size_t *head = slot_of(s, at, size);
    struct item *it = find(s, head, at, size);

    if (it) {
        it->times++;

        return it;
    }

    s->items[s->count] = (struct item){at, size, 1, *head};
    *head = ++s->count;
    return &s->items[s->count - 1];
}

static void drop(struct shelf *s, const uint8_t *at, size_t size) {
    struct item *it = find(s, slot_of(s, at, size), at, size);
    if (it) it->times = 0;
}

static int read_all(struct shelf *s, const uint8_t *in, size_t n) {
    /* `last`: the tag of the last command that was not an `R`, if that was an `A` (so it is on the shelf);
       NULL after a `D`, which has nothing left to take away. An `R` does not go through the text again:
       the time stays proportional to the input. */
    struct item *last = NULL;
    bool any = false;

    for (size_t i = 0; i < n;) {
        if (n - i < 1 + SIZE) return 1;
        size_t size = get(in + i + 1);
        if (size > n - i - 1 - SIZE) return 1;
        const uint8_t *at = in + i + 1 + SIZE;
        if (in[i] == 'R') {
            if (!any) return 1;
            if (last) last->times++;
        } else if (in[i] == 'A') last = add(s, at, size);
        else if (in[i] == 'D') { drop(s, at, size); last = NULL; }
        else return 1;
        any = true;
        i += 1 + SIZE + size;
    }
    return 0;
}

static bool write_all(const struct shelf *s, uint8_t *out, size_t cap, size_t *used) {
    enum { HEAD = SIZE + 4 };
    size_t to = 0;

    for (size_t i = 0; i < s->count; i++) {
        const struct item *it = &s->items[i];
        if (!it->times) continue;
        if (cap - to < HEAD || it->size > cap - to - HEAD) return false;
        put(out + to, it->size, SIZE);
        put(out + to + SIZE, it->times, 4);
        memcpy(out + to + HEAD, it->at, it->size);
        to += HEAD + it->size;
    }
    *used = to;
    return true;
}

int run(const uint8_t *in, size_t n, uint8_t *out, size_t cap, size_t *used) {
    *used = 0;
    size_t most = n / (1 + SIZE) + 1;
    struct shelf s = {calloc(most, sizeof *s.items), calloc(most, sizeof *s.heads), 0, most};
    int code = 3;
    if (s.items && s.heads) {

        code = read_all(&s, in, n);
        if (!code && !write_all(&s, out, cap, used)) code = 2;
    }
    free(s.items);
    free(s.heads);
    return code;
}
