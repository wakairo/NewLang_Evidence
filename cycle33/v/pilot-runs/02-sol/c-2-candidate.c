#include "pilot_abi.h"
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>

#define LIMIT (UINT64_C(1) << 32)
#define MARKER UINT64_C(173)
#define HEAD UINT64_C(32)
#define ROW_BYTES UINT64_C(24)
#define ID_BYTES UINT64_C(32)

enum { OK, NO_GENERATION, ABSENT, FOUND, RANGE, INVALID, ID_CONFLICT, OOM,
       WRITE_INTERRUPTED, ACK_LOST, READ_INTERRUPTED, REPLAY };

typedef struct { uint64_t lo, hi; } Bounds;
typedef struct { uint64_t id, lo, hi, value; } Offer;
typedef struct { Offer offer; uint64_t serial; } Receipt;
typedef struct { Offer offer; bool fresh; } Entry;
typedef struct { Entry *p; size_t n, cap; } Batch;
typedef struct { Bounds *b; uint32_t *v; size_t n; uint64_t serial; } Image;
typedef struct { Image im, old; Receipt *r; size_t nr; uint64_t last, end; } Ledger;
typedef struct { uint64_t kind, a, b, c; } Result;

/*@ assigns \nothing; ensures \result.kind == kind;
    ensures \result.a == 0 && \result.b == 0 && \result.c == 0; */
static Result status(uint64_t kind) { return (Result){kind, 0, 0, 0}; }
/*@ requires \valid_read(im);
    assigns \nothing;
    ensures \result.kind == kind && \result.a == im->serial;
    ensures \result.b == im->n && \result.c == 0; */
static Result image_result(uint64_t kind, const Image *im)
{
    return (Result){kind, im->serial, im->n, 0};
}

/*@ requires width > 0;
    assigns \nothing;
    ensures \result == PTRDIFF_MAX / width;
*/
static uint64_t capacity(size_t width)
{
    return (uint64_t)((size_t)PTRDIFF_MAX / width);
}

/*@ assigns \nothing;
    ensures \result <==> n*sizeof(Bounds) <= PTRDIFF_MAX &&
                          n*sizeof(uint32_t) <= PTRDIFF_MAX;
*/
static bool tables_fit(uint64_t n)
{
    return n <= capacity(sizeof(Bounds)) && n <= capacity(sizeof(uint32_t));
}

/*@ assigns \nothing; ensures \result <==> n*sizeof(Receipt) <= PTRDIFF_MAX; */
static bool receipts_fit(uint64_t n) { return n <= capacity(sizeof(Receipt)); }

static void close_image(Image *im)
{
    free(im->b);
    free(im->v);
    *im = (Image){0};
}

/* Move ownership; next's allocation is independent of both live images. */
static void install_image(Ledger *l, Image next)
{
    close_image(&l->old);
    l->old = l->im;
    l->im = next;
}

static void close_ledger(Ledger *l)
{
    close_image(&l->im);
    close_image(&l->old);
    free(l->r);
    *l = (Ledger){0};
}

static void close_batch(Batch *b)
{
    free(b->p);
    *b = (Batch){0};
}

/* The caller supplies an empty image and has checked tables_fit(n). */
static bool make_image(Image *im, size_t n, uint64_t serial)
{
    if (n != 0) {
        pilot_alloc_role(1);
        Bounds *b = malloc(n * sizeof *b);
        if (!b) return false;
        pilot_alloc_role(2);
        uint32_t *v = malloc(n * sizeof *v);
        if (!v) {
            free(b);
            return false;
        }
        im->b = b;
        im->v = v;
    }
    im->n = n;
    im->serial = serial;
    return true;
}

static Receipt *make_receipts(size_t n)
{
    pilot_alloc_role(3);
    return malloc(n * sizeof(Receipt));
}

/*@ requires old <= PTRDIFF_MAX / sizeof(Entry);
    assigns \nothing;
    ensures \result == 0 <==> old == PTRDIFF_MAX / sizeof(Entry);
    ensures \result != 0 ==> old < \result <= PTRDIFF_MAX / sizeof(Entry);
*/
static size_t grow(size_t old)
{
    const size_t max = (size_t)capacity(sizeof(Entry));
    if (old == max) return 0;
    if (old == 0) return 1;
    return old <= max / 2 ? 2 * old : max;
}

static uint64_t add_offer(Batch *b, Offer offer)
{
    if (b->n == b->cap) {
        size_t cap = grow(b->cap);
        if (cap == 0) return OOM;
        Entry *p = realloc(b->p, cap * sizeof *p);
        if (!p) return OOM;
        b->p = p;
        b->cap = cap;
    }
    b->p[b->n++] = (Entry){offer, false};
    return OK;
}

/*@ assigns \nothing;
    ensures \result <==> o.lo > LIMIT || o.hi > LIMIT || o.value > UINT32_MAX;
*/
static bool out_of_domain(Offer o)
{
    return o.lo > LIMIT || o.hi > LIMIT || o.value > UINT32_MAX;
}

/*@ assigns \nothing;
    ensures \result <==> a.lo == b.lo && a.hi == b.hi && a.value == b.value;
*/
static bool same_content(Offer a, Offer b)
{
    return a.lo == b.lo && a.hi == b.hi && a.value == b.value;
}

/*@ requires \valid_read(l) && \valid_read(l->r + (0..l->nr-1));
    assigns \result \from l, l->r, l->nr, l->r[0..l->nr-1], id;
    ensures \result == \null <==>
        (\forall integer i; 0 <= i < l->nr ==> l->r[i].offer.id != id);
    ensures \result != \null ==> (\exists integer j; 0 <= j < l->nr &&
        \result == &l->r[j] && l->r[j].offer.id == id);
*/
static const Receipt *find_receipt(const Ledger *l, uint64_t id)
{
    /*@ loop invariant 0 <= i <= l->nr;
        loop invariant \forall integer j; 0 <= j < i ==> l->r[j].offer.id != id;
        loop assigns i;
        loop variant l->nr - i;
    */
    for (size_t i = 0; i < l->nr; ++i)
        if (l->r[i].offer.id == id) return &l->r[i];
    return NULL;
}

/* Count or emit the same normalized stream. A gap leaves prev_hi unchanged. */
typedef struct { Image *dst; uint64_t n, prev_hi; uint32_t prev_v; } Stream;

/*@ predicate merges{L}(Stream *s, integer lo, integer v) =
      s->n != 0 && s->prev_hi == lo && s->prev_v == v;
*/
/*@ requires \valid(s);
    requires 0 <= s->n <= lo < hi <= LIMIT;
    requires s->dst != \null ==>
      \valid_read(s->dst) && \separated(s,s->dst) &&
      s->dst->n >= s->n && (!merges(s,lo,v) ==> s->dst->n > s->n) &&
      \valid(s->dst->b + (0..s->dst->n-1)) &&
      \valid(s->dst->v + (0..s->dst->n-1)) &&
      \separated(s, s->dst, s->dst->b + (0..s->dst->n-1),
                            s->dst->v + (0..s->dst->n-1));
    ensures s->prev_hi == hi && s->prev_v == v && s->dst == \old(s->dst);
    ensures s->n == \old(s->n) + (\old(merges(s,lo,v)) ? 0 : 1);
    ensures s->n <= hi;
    behavior count:
      assumes s->dst == \null;
      assigns s->n, s->prev_hi, s->prev_v;
    behavior extend:
      assumes s->dst != \null && merges(s,lo,v);
      assigns s->prev_hi, s->prev_v, s->dst->b[s->n-1].hi;
      ensures s->dst->b[s->n-1].hi == hi;
    behavior append:
      assumes s->dst != \null && !merges(s,lo,v);
      assigns s->n, s->prev_hi, s->prev_v, s->dst->b[s->n], s->dst->v[s->n];
      ensures s->dst->b[s->n-1].lo == lo && s->dst->b[s->n-1].hi == hi;
      ensures s->dst->v[s->n-1] == v;
    complete behaviors; disjoint behaviors;
*/
static void emit(Stream *s, uint64_t lo, uint64_t hi, uint32_t v)
{
    if (s->n != 0 && s->prev_hi == lo && s->prev_v == v) {
        if (s->dst) s->dst->b[s->n - 1].hi = hi;
    } else {
        if (s->dst) {
            s->dst->b[s->n] = (Bounds){lo, hi};
            s->dst->v[s->n] = v;
        }
        ++s->n;
    }
    s->prev_hi = hi;
    s->prev_v = v;
}

static uint64_t snapshot_stream(Image *dst, const Entry *p, size_t n)
{
    Stream s = { .dst = dst };
    for (size_t i = 0; i < n; ++i) {
        Offer o = p[i].offer;
        if (o.lo != o.hi) emit(&s, o.lo, o.hi, (uint32_t)o.value);
    }
    return s.n;
}

/* Only evaluate on elementary spans: inside one span no input changes. */
static uint64_t overlay(Image *dst, const Image *base, const Batch *batch)
{
    Stream s = { .dst = dst };
    size_t j = 0;
    for (uint64_t x = 0; x < LIMIT;) {
        uint64_t next = LIMIT;
        uint32_t value = 0;
        bool present = false;
        while (j < base->n && base->b[j].hi <= x) ++j;
        if (j < base->n) {
            Bounds q = base->b[j];
            if (x < q.lo) next = q.lo;
            else {
                next = q.hi;
                present = true;
                value = base->v[j];
            }
        }
        for (size_t i = 0; i < batch->n; ++i) {
            if (!batch->p[i].fresh) continue;
            Offer o = batch->p[i].offer;
            if (o.lo == o.hi) continue;
            if (x < o.lo) {
                if (o.lo < next) next = o.lo;
            } else if (x < o.hi) {
                if (o.hi < next) next = o.hi;
                present = true;
                value = (uint32_t)o.value;
            }
        }
        if (present) emit(&s, x, next, value);
        x = next;
    }
    return s.n;
}

/* A record is (serial, rows, delta-count, link), rows of (lo,hi,value),
   then delta-count rows of (id,lo,hi,value). Each field is eight LE bytes.
   A publication links to its previously visible current serial (or zero).
   Serial zero denotes retirement: empty payload, link is the retired serial.
   At the computed offset, exactly one atomic marker closes the record. */
/*@ requires \valid(len);
    assigns *len;
    ensures \result <==> HEAD + ROW_BYTES*n + ID_BYTES*d + 1 <= UINT64_MAX;
    ensures \result ==> *len == HEAD + ROW_BYTES*n + ID_BYTES*d + 1;
    ensures !\result ==> *len == \old(*len);
*/
static bool record_length(uint64_t n, uint64_t d, uint64_t *len)
{
    if (n > (UINT64_MAX - HEAD - 1) / ROW_BYTES) return false;
    uint64_t prefix = HEAD + ROW_BYTES * n;
    if (d > (UINT64_MAX - prefix - 1) / ID_BYTES) return false;
    *len = prefix + ID_BYTES * d + 1;
    return true;
}

/* These contracts frame C memory reachable by the candidate. The abstract
   store, observations and fault counters are outside that memory model. */
/*@ terminates \true; exits \false;
    assigns \nothing; ensures \result <= UINT8_MAX || \result == UINT64_MAX; */
extern uint64_t pilot_storage_read(uint64_t index);
/*@ requires byte <= UINT8_MAX; terminates \true; exits \false;
    assigns \nothing; ensures \result <= 1; */
extern uint64_t pilot_storage_write(uint64_t index, uint64_t byte);

/*@ requires \valid(pos) && \valid(word) && \separated(pos,word);
    requires *pos <= UINT64_MAX - 8;
    assigns *pos,*word;
    ensures \result ==> *pos == \old(*pos) + 8;
    ensures !\result ==> \old(*pos) <= *pos < \old(*pos) + 8;
*/
static bool read_word(uint64_t *pos, uint64_t *word)
{
    uint64_t acc = 0;
    /*@ loop invariant 0 <= i <= 8;
        loop invariant *pos == \at(*pos,Pre) + i;
        loop assigns i,*pos,acc;
        loop variant 8-i;
    */
    for (unsigned i = 0; i < 8; ++i) {
        uint64_t byte = pilot_storage_read(*pos);
        if (byte > UINT8_MAX) return false;
        acc = (acc >> 8) | (byte * (UINT64_C(1) << 56));
        ++*pos;
    }
    *word = acc;
    return true;
}

/*@ requires \valid(pos) && *pos <= UINT64_MAX - 8;
    assigns *pos;
    ensures \result ==> *pos == \old(*pos) + 8;
    ensures !\result ==> \old(*pos) <= *pos < \old(*pos) + 8;
*/
static bool write_word(uint64_t *pos, uint64_t word)
{
    /*@ loop invariant 0 <= i <= 8;
        loop invariant *pos == \at(*pos,Pre) + i;
        loop assigns i,*pos,word;
        loop variant 8-i;
    */
    for (unsigned i = 0; i < 8; ++i) {
        if (!pilot_storage_write(*pos, word & UINT8_MAX)) return false;
        ++*pos;
        word >>= 8;
    }
    return true;
}

typedef struct { uint64_t serial, n, d, link; } Header;
typedef struct { Header h; uint64_t payload; } Location;
typedef struct { Location current, old; uint64_t end, nr; } Scan;

/*@ requires \valid(pos) && \valid(h) && \separated(pos,h);
    requires *pos <= UINT64_MAX - HEAD;
    assigns *pos, *h;
    ensures \result ==> *pos == \old(*pos) + HEAD;
*/
static bool read_header(uint64_t *pos, Header *h)
{
    return read_word(pos, &h->serial) && read_word(pos, &h->n) && read_word(pos, &h->d) &&
           read_word(pos, &h->link);
}

/*@ requires \valid(s);
    requires s->end < end;
    requires payload == s->end + HEAD && payload < end;
    requires s->nr + h.d <= PTRDIFF_MAX / sizeof(Receipt);
    requires h.serial == 0 ==> h.d == 0 && h.link != 0 && h.link == s->old.h.serial;
    requires h.serial != 0 ==> h.serial > s->current.h.serial &&
        (h.link == 0 || h.link == s->current.h.serial);
    assigns *s;
    ensures s->end == end && s->nr == \old(s->nr) + h.d;
    ensures h.serial != 0 ==> s->current.h == h && s->current.payload == payload;
    ensures h.serial == 0 ==> s->current == \old(s->current);
    ensures h.serial == 0 || h.link == 0 ==> s->old.h.serial == 0 &&
        s->old.h.n == 0 && s->old.payload == 0;
    ensures h.serial != 0 && h.link != 0 ==> s->old == \old(s->current);
    ensures s->old.h.serial != 0 ==> s->old.h.serial < s->current.h.serial;
*/
static void accept_record(Scan *s, Header h, uint64_t payload, uint64_t end)
{
    if (h.serial == 0) s->old = (Location){0};
    else {
        s->old = h.link != 0 ? s->current : (Location){0};
        s->current = (Location){h, payload};
    }
    s->end = end;
    s->nr += h.d;
}

static uint64_t scan_store(uint64_t len, Scan *s)
{
    while (len - s->end >= HEAD) {
        uint64_t pos = s->end, span;
        Header h;
        if (!read_header(&pos, &h)) return READ_INTERRUPTED;
        if (!record_length(h.n, h.d, &span) || span > len - s->end) break;
        uint64_t end = s->end + span;
        if (pilot_storage_read(end - 1) != MARKER) return READ_INTERRUPTED;
        if (!receipts_fit(s->nr) || h.d > capacity(sizeof(Receipt)) - s->nr)
            return RANGE;
        accept_record(s, h, pos, end);
    }
    return OK;
}

/*@ requires \valid(pos) && \valid(r) && \separated(pos,r);
    requires *pos <= UINT64_MAX - ID_BYTES;
    assigns *pos, *r;
    ensures \result ==> *pos == \old(*pos) + ID_BYTES && r->serial == serial;
*/
static bool read_receipt(uint64_t *pos, uint64_t serial, Receipt *r)
{
    r->serial = serial;
    return read_word(pos, &r->offer.id) && read_word(pos, &r->offer.lo) &&
           read_word(pos, &r->offer.hi) && read_word(pos, &r->offer.value);
}

/* On a closed ledger, look up a receipt without publishing or allocating. */
static uint64_t find_on_disk(uint64_t end, uint64_t id, Receipt *r)
{
    uint64_t pos = 0;
    while (pos < end) {
        Header h;
        if (!read_header(&pos, &h)) return READ_INTERRUPTED;
        pos += ROW_BYTES * h.n;
        for (uint64_t i = 0; i < h.d; ++i) {
            if (!read_receipt(&pos, h.serial, r)) return READ_INTERRUPTED;
            if (r->offer.id == id) return REPLAY;
        }
        ++pos;
    }
    return ABSENT;
}

static bool load_receipts(Receipt *r, uint64_t end)
{
    uint64_t pos = 0;
    size_t nr = 0;
    while (pos < end) {
        Header h;
        if (!read_header(&pos, &h)) return false;
        pos += ROW_BYTES * h.n;
        for (uint64_t i = 0; i < h.d; ++i)
            if (!read_receipt(&pos, h.serial, &r[nr++])) return false;
        ++pos;
    }
    return true;
}

/* loc is either absent or describes a complete committed image. */
static uint64_t load_image(Image *im, Location loc)
{
    if (!make_image(im, (size_t)loc.h.n, loc.h.serial)) return OOM;
    uint64_t pos = loc.payload;
    for (size_t i = 0; i < im->n; ++i) {
        uint64_t value;
        Bounds *b = &im->b[i];
        if (!read_word(&pos, &b->lo) || !read_word(&pos, &b->hi) ||
            !read_word(&pos, &value)) return READ_INTERRUPTED;
        im->v[i] = (uint32_t)value;
    }
    return OK;
}

/* 'out' is empty; on failure it is empty again, on success it owns all
   reconstructed resources. 's' describes the committed prefix. */
static uint64_t load(Ledger *out, uint64_t seed, Scan s)
{
    if (!tables_fit(s.current.h.n) || !tables_fit(s.old.h.n)) return RANGE;
    uint64_t code = load_image(&out->im, s.current);
    if (code == OK) code = load_image(&out->old, s.old);
    if (code == OK && s.nr != 0) {
        out->r = make_receipts((size_t)s.nr);
        if (!out->r) code = OOM;
        else if (!load_receipts(out->r, s.end)) code = READ_INTERRUPTED;
    }
    if (code != OK) {
        close_ledger(out);
        return code;
    }
    out->nr = (size_t)s.nr;
    out->end = s.end;
    out->last = s.current.h.serial != 0 ? s.current.h.serial : seed;
    return OK;
}

static uint64_t append_record(uint64_t end, const Image *im,
                              const Receipt *r, size_t start, size_t nr,
                              uint64_t link)
{
    const uint64_t len = pilot_storage_len();
    if (len != end) {
        Scan s = {0};
        uint64_t code = scan_store(len, &s);
        if (code != OK) return code;
        if (s.end != end) return READ_INTERRUPTED;
        if (!pilot_storage_truncate(end)) return WRITE_INTERRUPTED;
    }
    uint64_t pos = end;
    if (!write_word(&pos, im->serial) || !write_word(&pos, im->n) ||
        !write_word(&pos, nr - start) || !write_word(&pos, link)) return WRITE_INTERRUPTED;
    for (size_t i = 0; i < im->n; ++i)
        if (!write_word(&pos, im->b[i].lo) || !write_word(&pos, im->b[i].hi) ||
            !write_word(&pos, im->v[i])) return WRITE_INTERRUPTED;
    for (size_t i = start; i < nr; ++i) {
        Offer o = r[i].offer;
        if (!write_word(&pos, o.id) || !write_word(&pos, o.lo) ||
            !write_word(&pos, o.hi) || !write_word(&pos, o.value)) return WRITE_INTERRUPTED;
    }
    uint64_t ack = pilot_storage_commit(pos, MARKER);
    return ack == 1 ? OK : ack == 2 ? ACK_LOST : WRITE_INTERRUPTED;
}

/* Classify the proposal without allocating. When not loaded, this ledger
   descriptor supplies just the framing metadata, not table pointers. */
static uint64_t classify(const Ledger *l, Batch *batch, bool replace, bool loaded,
                         size_t *added, bool *conflicts)
{
    bool invalid = false, conflict = false;
    size_t delta = 0;
    uint64_t prev_lo = 0, nonempty_hi = 0;
    for (size_t i = 0; i < batch->n; ++i) {
        Offer o = batch->p[i].offer;
        if (o.lo > o.hi) invalid = true;
        if (replace) {
            if (i != 0 && o.lo <= prev_lo) invalid = true;
            if (o.lo < o.hi) {
                if (o.lo < nonempty_hi) invalid = true;
                nonempty_hi = o.hi;
            }
            prev_lo = o.lo;
        } else {
            if (o.id == 0) {
                invalid = true;
                batch->p[i].fresh = false;
                continue;
            }
            Receipt disk;
            const Receipt *r = NULL;
            if (loaded) r = find_receipt(l, o.id);
            else if (l->nr != 0 && o.id != 0) {
                uint64_t code = find_on_disk(l->end, o.id, &disk);
                if (code != REPLAY && code != ABSENT) return code;
                if (code == REPLAY) r = &disk;
            }
            if (r) {
                batch->p[i].fresh = false;
                if (!same_content(r->offer, o)) conflict = true;
            } else {
                size_t j = 0;
                while (j < i && batch->p[j].offer.id != o.id) ++j;
                batch->p[i].fresh = j == i;
                if (j == i) ++delta;
                else if (!same_content(batch->p[j].offer, o)) conflict = true;
            }
        }
    }
    if (replace || delta != 0) {
        uint64_t min_span;
        if (l->last == UINT64_MAX || delta > capacity(sizeof(Receipt)) - l->nr ||
            !record_length(0, delta, &min_span) || min_span > UINT64_MAX - l->end)
            return RANGE;
    }
    if (invalid) return INVALID;
    *added = delta;
    *conflicts = conflict;
    return OK;
}

/* Prepare exact sizes before allocating; old stays live through the marker. */
static Result publish(Ledger *l, const Batch *batch, bool replace, size_t delta,
                      bool conflict, bool from_disk)
{
    uint64_t n = replace ? snapshot_stream(NULL, batch->p, batch->n) : overlay(NULL, &l->im, batch);
    uint64_t span;
    if (!tables_fit(n) || !record_length(n, delta, &span) || span > UINT64_MAX - l->end)
        return status(RANGE);
    if (conflict) return status(ID_CONFLICT);
    const uint64_t serial = l->last + 1;
    Image next = {0};
    if (!make_image(&next, (size_t)n, serial)) return status(OOM);
    if (replace) snapshot_stream(&next, batch->p, batch->n);
    else overlay(&next, &l->im, batch);
    const size_t nr = l->nr + delta;
    Receipt *history = NULL;
    if (delta != 0 || (from_disk && nr != 0)) {
        history = make_receipts(nr);
        if (!history) {
            close_image(&next);
            return status(OOM);
        }
        if (from_disk) {
            if (l->nr != 0 && !load_receipts(history, l->end)) {
                free(history);
                close_image(&next);
                return status(READ_INTERRUPTED);
            }
        } else {
            for (size_t i = 0; i < l->nr; ++i) history[i] = l->r[i];
        }
        size_t j = l->nr;
        if (!replace) {
            for (size_t i = 0; i < batch->n; ++i)
                if (batch->p[i].fresh) history[j++] = (Receipt){batch->p[i].offer, serial};
        }
    }
    uint64_t code = append_record(l->end, &next, history, l->nr, nr, l->im.serial);
    if (code != OK && code != ACK_LOST) {
        free(history);
        close_image(&next);
        return status(code);
    }
    install_image(l, next);
    if (history) {
        free(l->r);
        l->r = history;
        l->nr = nr;
    }
    l->last = serial;
    l->end += span;
    return code == OK ? image_result(OK, &l->im) : status(ACK_LOST);
}

/*@ predicate covers{L}(Image *im, integer i, integer x) =
      0 <= i < im->n && im->b[i].lo <= x < im->b[i].hi;
    predicate visible{L}(Image *im, integer gen) =
      im->serial != 0 && (gen == 0 || gen == im->serial);
*/
/*@ requires \valid_read(im);
    requires \valid_read(im->b + (0..im->n-1));
    requires \valid_read(im->v + (0..im->n-1));
    requires \forall integer i,j; 0 <= i < j < im->n ==> im->b[i].hi <= im->b[j].lo;
    requires \forall integer i; 0 <= i < im->n ==> im->b[i].lo < im->b[i].hi;
    requires op == 2 || op == 3 || op == 4;
    assigns \nothing;
    ensures op == 2 && arg > UINT32_MAX ==> \result.kind == RANGE;
    ensures (op != 2 || arg <= UINT32_MAX) && !visible(im,gen) ==>
      \result.kind == NO_GENERATION;
    ensures visible(im,gen) && op == 3 ==>
      \result.kind == OK && \result.a == im->serial && \result.b == im->n;
    ensures visible(im,gen) && op == 4 && arg < im->n ==>
      \result.kind == OK && \result.a == im->b[arg].lo &&
      \result.b == im->b[arg].hi && \result.c == im->v[arg];
    ensures visible(im,gen) && op == 4 && arg >= im->n ==>
      \result.kind == ABSENT && \result.a == im->serial;
    ensures visible(im,gen) && op == 2 && arg <= UINT32_MAX ==>
      ( (\result.kind == FOUND && \result.a == im->serial &&
          (\exists integer i; covers(im,i,arg) && \result.b == im->v[i])) ||
        (\result.kind == ABSENT && \result.a == im->serial &&
          (\forall integer i; !covers(im,i,arg))) );
*/
static Result inspect(const Image *im, uint64_t op, uint64_t gen, uint64_t arg)
{
    if (op == 2 && arg > UINT32_MAX) return status(RANGE);
    if (im->serial == 0 || (gen != 0 && gen != im->serial)) return status(NO_GENERATION);
    if (op == 3) return image_result(OK, im);
    if (op == 4) {
        if (arg < im->n) return (Result){OK, im->b[arg].lo, im->b[arg].hi, im->v[arg]};
    } else {
        size_t lo = 0, hi = im->n;
        /*@ loop invariant 0 <= lo <= hi <= im->n;
            loop invariant \forall integer i; i < lo || i >= hi ==> !covers(im,i,arg);
            loop assigns lo,hi;
            loop variant hi-lo;
        */
        while (lo < hi) {
            size_t mid = lo + (hi - lo) / 2;
            Bounds b = im->b[mid];
            if (arg < b.lo) hi = mid;
            else if (arg >= b.hi) lo = mid + 1;
            else return (Result){FOUND, im->serial, im->v[mid], 0};
        }
    }
    return (Result){ABSENT, im->serial, 0, 0};
}

/*@ requires \valid_read(l);
    assigns \result \from l, gen, l->old.serial;
    ensures gen != 0 && gen == l->old.serial ==> \result == &l->old;
    ensures gen == 0 || gen != l->old.serial ==> \result == &l->im;
*/
static const Image *select_image(const Ledger *l, uint64_t gen)
{
    return gen != 0 && gen == l->old.serial ? &l->old : &l->im;
}

/* A failed reopen has no visible image. An ensuing writer uses that empty
   base, but must still honor the durable serial floor and IDs. */
static Result propose(Ledger *l, bool *loaded, uint64_t seed, Batch *b, bool replace)
{
    if (!replace && b->n == 0) return image_result(OK, &l->im);
    /* Establish domain errors before any potentially interrupted disk reads. */
    for (size_t i = 0; i < b->n; ++i)
        if (out_of_domain(b->p[i].offer)) return status(RANGE);
    Ledger tmp = {0};
    Scan s = {0};
    if (!*loaded) {
        uint64_t code = scan_store(pilot_storage_len(), &s);
        if (code != OK) return status(code);
        tmp.last = s.current.h.serial != 0 ? s.current.h.serial : seed;
        tmp.end = s.end;
        tmp.nr = (size_t)s.nr;
    }
    size_t delta;
    bool conflict;
    uint64_t code = classify(*loaded ? l : &tmp, b, replace, *loaded, &delta, &conflict);
    if (code != OK) return status(code);
    if (!replace && delta == 0)
        return conflict ? status(ID_CONFLICT) : image_result(REPLAY, &l->im);
    if (*loaded) return publish(l, b, replace, delta, conflict, false);
    Result r = publish(&tmp, b, replace, delta, conflict, true);
    if (r.kind == OK || r.kind == ACK_LOST) {
        *l = tmp;
        *loaded = true;
    } else close_ledger(&tmp);
    return r;
}

static Result retire(Ledger *l, uint64_t serial)
{
    if (serial == 0 || serial != l->old.serial) return status(INVALID);
    if (HEAD + 1 > UINT64_MAX - l->end) return status(RANGE);
    const Image none = {0};
    uint64_t code = append_record(l->end, &none, NULL, 0, 0, serial);
    if (code == OK || code == ACK_LOST) {
        close_image(&l->old);
        l->end += HEAD + 1;
    }
    return status(code);
}

/*@ requires i < UINT64_MAX / 6;
    assigns \nothing;
    ensures \result == 1 + 6*i && \result + 5 <= UINT64_MAX;
*/
static uint64_t operation_offset(uint64_t i) { return 1 + 6 * i; }

void pilot_main(void)
{
    Ledger l = {0};
    Batch batch = {0};
    bool loaded = true, seeded = false;
    uint64_t seed = 0;
    const uint64_t count = pilot_get(0);
    for (uint64_t i = 0; i < count; ++i) {
        pilot_control(i);
        const uint64_t p = operation_offset(i);
        uint64_t op = pilot_get(p), a = pilot_get(p + 1), b = pilot_get(p + 2);
        uint64_t c = pilot_get(p + 3), d = pilot_get(p + 4);
        (void)pilot_get(p + 5);
        Result r = status(OK);
        switch (op) {
        case 1: {
            Entry e = {{0, a, b, c}, false};
            Batch one = {&e, 1, 1};
            r = propose(&l, &loaded, seed, &one, true);
            break;
        }
        case 2: case 3: case 4:
            r = inspect(select_image(&l, a), op, a, b);
            break;
        case 5:
            close_image(&l.im);
            close_image(&l.old);
            break;
        case 6:
            close_batch(&batch);
            break;
        case 7:
            r = status(add_offer(&batch, (Offer){a, b, c, d}));
            break;
        case 8: case 16:
            r = propose(&l, &loaded, seed, &batch, op == 16);
            break;
        case 9: {
            if (loaded) {
                const Receipt *hit = find_receipt(&l, a);
                r = hit ? (Result){REPLAY, hit->serial, 0, 0} : status(ABSENT);
            } else {
                Scan s = {0};
                Receipt hit;
                uint64_t code = scan_store(pilot_storage_len(), &s);
                if (code == OK)
                    code = s.nr == 0 ? ABSENT : find_on_disk(s.end, a, &hit);
                r = code == REPLAY ? (Result){REPLAY, hit.serial, 0, 0} : status(code);
            }
            break;
        }
        case 10: case 14: {
            Ledger tmp = {0};
            if (op == 14) {
                close_ledger(&l);
                close_batch(&batch);
                loaded = false;
            }
            Scan s = {0};
            uint64_t code = scan_store(pilot_storage_len(), &s);
            if (code == OK) code = load(&tmp, seed, s);
            if (code == OK) {
                close_ledger(&l);
                l = tmp;
                loaded = true;
                r = image_result(OK, &l.im);
            } else r = status(code);
            break;
        }
        case 11:
            r = retire(&l, a);
            break;
        case 12:
            break;
        case 13:
            if (!tables_fit(a) || !receipts_fit(b)) r = status(RANGE);
            break;
        case 17:
            if (seeded || l.last != 0 || !loaded) r = status(INVALID);
            else {
                seeded = true;
                seed = a;
                l.last = a;
            }
            break;
        default:
            r = status(INVALID);
            break;
        }
        pilot_out(r.kind, r.a, r.b, r.c);
    }
    close_batch(&batch);
    close_ledger(&l);
}
