#include "run.h"
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

enum { SIZE = 2 };

/* A tag: `size` bytes of the input at `at`, added `times` times; 0: taken away.
   `next` is the next tag with the same hash, counted from 1; 0 is the end. */
struct item { const uint8_t *at; size_t size, times, next; };
struct shelf { struct item *items; size_t *heads; size_t count, slots; };

/* For the proofs: the input `In`, `N`; `M` is the number of `A` and `R` commands so far. */
//@ ghost const uint8_t *In; size_t N, M;

/*@ // The text lies in the input.
    predicate tag(uint8_t *at, integer size) =
      \base_addr(at) == \base_addr(In) && 0 <= at - In && 0 <= size && at - In + size <= N;
    predicate written(uint8_t *in, integer n) =
      \forall uint8_t *p; \base_addr(p) == \base_addr(in) && 0 <= p - in < n ==> \initialized(p);
    predicate layout(struct shelf *s) =
      \valid(s) && s->count <= M <= s->slots && 0 < s->slots <= N + 1 &&
      \valid(s->items + (0 .. s->slots - 1)) && \valid(s->heads + (0 .. s->slots - 1)) &&
      \separated(s, s->items + (..), s->heads + (..), In + (..)) &&
      \valid_read(In + (0 .. N - 1)) && written(In, N) && \object_pointer(In);
    predicate heads(struct shelf *s) = \forall integer k; 0 <= k < s->slots ==> s->heads[k] <= s->count;
    predicate nexts(struct shelf *s) = \forall integer k; 0 <= k < s->count ==> s->items[k].next <= s->count;
    predicate times(struct shelf *s) = \forall integer k; 0 <= k < s->count ==> s->items[k].times <= M;
    predicate tags(struct shelf *s) =
      \forall integer k; 0 <= k < s->count ==> tag(s->items[k].at, s->items[k].size);
    predicate shelf(struct shelf *s) = layout(s) && heads(s) && nexts(s) && times(s) && tags(s); */

/*@ requires \valid_read(p + (0 .. SIZE - 1));
    assigns \nothing; */
static size_t get(const uint8_t *p) {
    size_t v = 0;
    /*@ loop invariant 0 <= i <= SIZE && (i == 0 ==> v == 0) && (i == 1 ==> v <= 255);
        loop assigns i, v; */
    for (int i = 0; i < SIZE; i++) v = v * 256 + p[i];
    return v;
}

/*@ requires 0 <= size <= 8 && \valid(p + (0 .. size - 1));
    assigns p[0 .. size - 1]; */
static void put(uint8_t *p, size_t v, int size) {
    /*@ loop invariant 0 <= i <= size;
        loop assigns i, p[0 .. size - 1]; */
    for (int i = 0; i < size; i++)
        p[i] = (uint8_t)(v >> 8 * (size - 1 - i)); /* wanted: only the low byte */
}

/*@ requires shelf(s) && tag(at, size);
    assigns \nothing;
    ensures \exists integer j; 0 <= j < s->slots && \result == s->heads + j; */
static size_t *slot_of(struct shelf *s, const uint8_t *at, size_t size) {
    size_t h = 5381;
    /*@ loop invariant i <= size;
        loop assigns i, h; */
    for (size_t i = 0; i < size; i++)
        h = h * 33 + at[i]; /* wanted: the hash may wrap */
    return &s->heads[h % s->slots];
}

/* Unlinks the tags that were taken away. */
/*@ requires shelf(s) && tag(at, size);
    requires \exists integer j; 0 <= j < s->slots && link == s->heads + j;
    assigns s->heads[0 .. N], s->items[0 .. N];
    ensures shelf(s);
    ensures \result == \null || \exists integer j; 0 <= j < s->count && \result == s->items + j; */
static struct item *find(struct shelf *s, size_t *link, const uint8_t *at, size_t size) {
    /*@ loop invariant layout(s);
        loop invariant heads(s);
        loop invariant nexts(s);
        loop invariant times(s);
        loop invariant tags(s);
        loop invariant (\exists integer j; 0 <= j < s->slots && link == s->heads + j) ||
                       (\exists integer j; 0 <= j < s->count && link == &s->items[j].next);
        loop assigns link, \at(s->heads, Pre)[0 .. N], \at(s->items, Pre)[0 .. N]; */
    while (*link) {
        //@ assert *link <= s->count;
        struct item *it = &s->items[*link - 1];
        if (!it->times) { *link = it->next; continue; }
        if (it->size == size && !memcmp(it->at, at, size)) return it;
        link = &it->next;
    }
    return NULL;
}

/*@ requires shelf(s) && tag(at, size) && M < s->slots;
    assigns M, s->count, s->heads[0 .. N], s->items[0 .. N];
    ensures shelf(s) && M == \old(M) + 1;
    ensures \exists integer j; 0 <= j < s->count && \result == s->items + j; */
static struct item *add(struct shelf *s, const uint8_t *at, size_t size) {
    size_t *head = slot_of(s, at, size);
    struct item *it = find(s, head, at, size);
    //@ ghost M++;
    if (it) {
        it->times++;
        /*@ assert layout(s); */ /*@ assert heads(s); */ /*@ assert nexts(s); */ /*@ assert times(s); */ /*@ assert tags(s); */
        //@ assert \exists integer j; 0 <= j < s->count && it == s->items + j;
        return it;
    }
    //@ assert *head <= s->count;
    s->items[s->count] = (struct item){at, size, 1, *head};
    //@ assert tag(s->items[s->count].at, s->items[s->count].size) && tags(s);
    *head = ++s->count;
    /*@ assert layout(s); */ /*@ assert heads(s); */ /*@ assert nexts(s); */ /*@ assert times(s); */ /*@ assert tags(s); */
    //@ assert \let j = s->count - 1; 0 <= j < s->count && &s->items[s->count - 1] == s->items + j;
    return &s->items[s->count - 1];
}

/*@ requires shelf(s) && tag(at, size);
    assigns s->heads[0 .. N], s->items[0 .. N];
    ensures shelf(s); */
static void drop(struct shelf *s, const uint8_t *at, size_t size) {
    struct item *it = find(s, slot_of(s, at, size), at, size);
    if (it) it->times = 0;
}

/*@ requires shelf(s) && M == 0 && in == In && n == N && s->slots == n / (1 + SIZE) + 1;
    assigns M, s->count, s->heads[0 .. N], s->items[0 .. N];
    ensures shelf(s); */
static int read_all(struct shelf *s, const uint8_t *in, size_t n) {
    /* The tag that the last command other than `R` put on the shelf; NULL if that was a `D`: once more changes nothing. */
    struct item *last = NULL;
    /*@ loop invariant shelf(s) && i <= n && (1 + SIZE) * M <= i;
        loop invariant last == \null || \exists integer j; 0 <= j < s->count && last == s->items + j;
        loop assigns i, last, M, s->count, \at(s->heads, Pre)[0 .. N], \at(s->items, Pre)[0 .. N]; */
    for (size_t i = 0; i < n;) {
        if (n - i < 1 + SIZE) return 1;
        size_t size = get(in + i + 1);
        if (size > n - i - 1 - SIZE) return 1;
        const uint8_t *at = in + i + 1 + SIZE;
        if (in[i] == 'A') last = add(s, at, size);
        else if (in[i] == 'D') {
            drop(s, at, size);
            last = NULL;
        } else if (in[i] == 'R' && i) { /* not the first command */
            //@ assert last == \null || last->times <= M;
            //@ ghost M++;
            if (last) last->times++;
            /*@ assert layout(s); */ /*@ assert heads(s); */ /*@ assert nexts(s); */ /*@ assert times(s); */ /*@ assert tags(s); */
        } else return 1;
        i += 1 + SIZE + size;
    }
    return 0;
}

/*@ requires shelf(s) && \valid(out + (0 .. cap - 1)) && \valid(used) && \object_pointer(out);
    requires \separated(out + (0 .. cap - 1), In + (0 .. N - 1));
    requires \separated(used, s, s->items + (..), In + (0 .. N - 1), out + (0 .. cap - 1));
    requires \separated(out + (0 .. cap - 1), s, s->items + (..));
    assigns out[0 .. cap - 1], *used; */
static bool write_all(const struct shelf *s, uint8_t *out, size_t cap, size_t *used) {
    enum { HEAD = SIZE + 4 };
    size_t to = 0;
    /*@ loop invariant i <= s->count && to <= cap;
        loop assigns i, to, out[0 .. cap - 1]; */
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

/*@ requires P1: \valid_read(in + (0 .. n - 1)) && written(in, n) && \object_pointer(in) &&
                 \valid(out + (0 .. cap - 1)) && \object_pointer(out) && \valid(used) &&
                 \separated(in + (0 .. n - 1), out + (0 .. cap - 1), used);
    requires P2: n <= 1 << 62 && cap <= 1 << 62; */
int run(const uint8_t *in, size_t n, uint8_t *out, size_t cap, size_t *used) {
    *used = 0;
    size_t most = n / (1 + SIZE) + 1;
    struct shelf s = {calloc(most, sizeof *s.items), calloc(most, sizeof *s.heads), 0, most};
    int code = 3;
    if (s.items && s.heads) {
        /*@ admit P4: \valid(s.items + (0 .. most - 1)) && \valid(s.heads + (0 .. most - 1)) &&
              (\forall integer k; 0 <= k < most ==> s.heads[k] == 0) &&
              \separated(&s, s.items + (..), s.heads + (..), in + (..)) &&
              \separated(&s, s.items + (..), s.heads + (..), out + (..)) &&
              \separated(&s, s.items + (..), s.heads + (..), used); */
        //@ ghost In = in; N = n; M = 0;
        code = read_all(&s, in, n);
        if (!code && !write_all(&s, out, cap, used)) code = 2;
    }
    free(s.items);
    free(s.heads);
    return code;
}
