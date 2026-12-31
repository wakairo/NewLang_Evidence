#include <stddef.h>
#include <stdint.h>

enum { FRAME = 16, IMAGE = 512, DISK = 1025, RAM = 768, RESULT = 1555 };
enum { OK, BAD, MISSING, FULL, BUSY, CONFLICT, STALE, GONE };

enum {
    D_CELLS = 0, D_REV = 32, D_HIGH = 34, D_FLOOR = 36,
    D_NRECEIPTS = 38, D_RECEIPTS = 39, D_SLOTS = 71, D_SLOT_SIZE = 37,
    D_JOB = 219, D_CUT = 220, D_DONE = 222, D_TARGET = 223,
    D_VERSIONS = 224,
    R_ACTIVE = 0, R_ID = 1, R_CAPTURE = 3, R_NOPS = 35, R_OPS = 36,
    R_CURSORS = 68, R_CURSOR_SIZE = 10, R_CAPTURE_REV = 108
};
enum { UNSET, BEFORE, AT, AFTER };

_Static_assert(D_CELLS + 32 <= D_REV, "cells do not overlap the revision");
_Static_assert(D_REV + 2 <= D_HIGH && D_HIGH + 2 <= D_FLOOR &&
               D_FLOOR + 2 <= D_NRECEIPTS && D_NRECEIPTS + 1 <= D_RECEIPTS,
               "durable metadata fields do not overlap");
_Static_assert(R_ACTIVE + 1 <= R_ID && R_ID + 2 <= R_CAPTURE &&
               R_CAPTURE + 32 <= R_NOPS && R_NOPS + 1 <= R_OPS,
               "transaction metadata and captured cells do not overlap");
_Static_assert(D_RECEIPTS + 4 * 8 <= D_SLOTS, "receipts do not overlap snapshots");
_Static_assert(0 + 2 <= 2 && 2 + 1 <= 3 && 3 + 32 <= 35 &&
               35 + 2 <= D_SLOT_SIZE,
               "snapshot generation, state, cells and pin do not overlap");
_Static_assert(D_SLOTS + D_SLOT_SIZE * 4 <= D_JOB, "snapshots do not overlap the job");
_Static_assert(D_JOB + 1 <= D_CUT && D_CUT + 2 <= D_DONE &&
               D_DONE + 1 <= D_TARGET, "job fields do not overlap");
_Static_assert(D_TARGET + 1 <= D_VERSIONS, "job state does not overlap versions");
_Static_assert(D_VERSIONS + 2 * 32 <= IMAGE, "versions fit in the durable image");
_Static_assert(UINT32_MAX == UINT32_C(0xffffffff),
               "conflict and stamp masks cover all 32 keys");
/* RESTORE reads snapshot cells while updating live cells and version stamps. */
_Static_assert(D_CELLS + 32 <= D_SLOTS &&
               D_SLOTS + D_SLOT_SIZE * 4 <= D_VERSIONS,
               "restore destinations do not overlap snapshot data");
_Static_assert(R_OPS + 4 * 8 <= R_CURSORS, "staged operations do not overlap cursors");
_Static_assert(R_CURSORS - R_OPS == 4 * 8,
               "eight four-byte staged operations fit before the cursors");
_Static_assert(9 + 1 <= R_CURSOR_SIZE, "cursor position fits in each cursor");
_Static_assert(R_CURSORS + R_CURSOR_SIZE * 4 <= R_CAPTURE_REV,
               "cursors do not overlap the captured revision");
_Static_assert(R_CAPTURE_REV + 2 <= RAM, "transaction state fits in RAM");
_Static_assert(1 + 2 * IMAGE == DISK, "selector and both images fit in disk");
_Static_assert(DISK - 1 <= 65535u && IMAGE + 1 <= 65535u,
               "plan offsets and count fit in wire words");
_Static_assert(FRAME + 3 * (IMAGE + 1) == RESULT, "full publication plan fits in output");

static unsigned word(const uint8_t *p, size_t offset)
{
    return p[offset] + 256u * p[offset + 1];
}

static void put_word(uint8_t *p, size_t offset, unsigned value)
{
    p[offset] = (uint8_t)value;
    p[offset + 1] = (uint8_t)(value / 256u);
}

/* All durable writes to a key use the same revision stamp representation. */
static void stamp_cell(uint8_t *image, unsigned key, unsigned revision)
{
    put_word(image, D_VERSIONS + 2u * key, revision);
}

/* Maintenance writes stamp the key even when its value does not change.
   Revisions never wrap, so a stamp newer than the captured revision detects
   an intervening write even if the cell has returned to its original value. */
static void maintenance_cell(uint8_t *image, unsigned key, uint8_t value,
                             unsigned revision)
{
    image[D_CELLS + key] = value;
    stamp_cell(image, key, revision);
}

/* Revision-advancing operations record the same revision in the image and reply. */
static void record_revision(uint8_t *image, uint8_t *out, unsigned revision)
{
    put_word(image, D_REV, revision);
    put_word(out, 6, revision);
}

static void write_entry(uint8_t *out, size_t index, unsigned offset, uint8_t value)
{
    put_word(out, FRAME + 3 * index, offset);
    out[FRAME + 3 * index + 2] = value;
}

static void publish(uint8_t *out, const uint8_t *image, unsigned selector)
{
    unsigned next = selector ^ 1u;
    unsigned base = 1u + next * IMAGE;
    size_t i;

    /* Prepare the entire inactive image; the selector write is the publication point.
       Before that write, every prefix leaves the active image unchanged. A later
       attempt overwrites the whole inactive image again, repairing any partial
       preparation from earlier cuts before publishing it. The candidate is based
       on the active image, not the possibly partially written inactive image.
       Every byte is emitted even when its value is unchanged. */
    /* Cells, revision stamps, receipts, snapshots and job state are published
       together, so recovery cannot combine metadata from different images. */
    for (i = 0; i < IMAGE; ++i)
        write_entry(out, i, base + (unsigned)i, image[i]);
    write_entry(out, IMAGE, 0, (uint8_t)next);
    put_word(out, 10, IMAGE + 1);
}

static unsigned slot_offset(unsigned slot)
{
    return D_SLOTS + D_SLOT_SIZE * slot;
}

static unsigned cursor_offset(unsigned slot)
{
    return R_CURSORS + R_CURSOR_SIZE * slot;
}

static int snapshot_current(const uint8_t *image, unsigned slot, unsigned generation)
{
    unsigned s;
    /* Cursor views are validated when created; also bound the lookup here. */
    if (slot >= 4) return 0;
    s = slot_offset(slot);
    return image[s + 2] && word(image, s) == generation;
}

static int cursor_current(const uint8_t *image, const uint8_t *cursor)
{
    unsigned view = cursor[1];
    if (view == 255)
        return word(cursor, 4) == word(image, D_REV);
    return snapshot_current(image, view, word(cursor, 2));
}

static uint8_t cursor_cell(const uint8_t *image, const uint8_t *cursor, unsigned key)
{
    if (cursor[1] == 255)
        return image[D_CELLS + key];
    return image[slot_offset(cursor[1]) + 3 + key];
}

/* SET is a point operation; all other staged operations use half-open ranges. */
static unsigned staged_end(const uint8_t *ram, unsigned p)
{
    return ram[p] == 2 ? ram[p + 1] + 1u : ram[p + 2];
}

static int staged_versions_current(const uint8_t *image, const uint8_t *ram)
{
    unsigned captured_rev = word(ram, R_CAPTURE_REV);
    uint32_t checked = 0;
    unsigned i;
    /* Every key stamp is at most the durable revision. If the revision has
       not advanced since BEGIN, no staged key can have a newer stamp. When
       it has advanced, check the bounded staged ranges explicitly. */
    if (word(image, D_REV) == captured_rev) return 1;
    for (i = 0; i < ram[R_NOPS]; ++i) {
        unsigned p = R_OPS + 4u * i;
        unsigned k, end = staged_end(ram, p);
        for (k = ram[p + 1]; k < end; ++k) {
            uint32_t bit = UINT32_C(1) << k;
            if (checked & bit) continue;
            checked |= bit;
            if (word(image, D_VERSIONS + 2u * k) > captured_rev)
                return 0;
            /* All valid staged keys are in 0..31; once every key has been
               checked, later ranges cannot introduce another conflict. */
            if (checked == UINT32_MAX) return 1;
        }
    }
    return 1;
}

/* Apply one staged write consistently to captured reads and commit overlays. */
static uint8_t apply_staged_cell(const uint8_t *ram, unsigned p, uint8_t value)
{
    switch (ram[p]) {
    case 2: return ram[p + 3];
    case 3: return (uint8_t)(value + ram[p + 3]);
    case 4: return 0;
    case 21: /* EXPECT checks the commit overlay, not the captured read. */
    default: return value;
    }
}

/* Use the same staged interval boundaries for reads and conflict checks. */
static int staged_covers(const uint8_t *ram, unsigned p, unsigned key)
{
    return key >= ram[p + 1] && key < staged_end(ram, p);
}

static uint8_t staged_value(const uint8_t *ram, unsigned key, uint8_t value)
{
    unsigned i;
    for (i = 0; i < ram[R_NOPS]; ++i) {
        unsigned p = R_OPS + 4u * i;
        if (!staged_covers(ram, p, key)) continue;
        /* Predicates affect commit validation, not the captured read view.
           Adding zero also leaves this view unchanged; it still participates
           in conflict detection and stamping at commit. The shared helper
           handles both cases without changing the captured view. */
        value = apply_staged_cell(ram, p, value);
    }
    return value;
}

/* Evaluate predicates at their position in the ordered candidate overlay. */
static int apply_staged_overlay(uint8_t *overlay, const uint8_t *ram)
{
    unsigned i;
    for (i = 0; i < ram[R_NOPS]; ++i) {
        unsigned p = R_OPS + 4u * i;
        unsigned k, end = staged_end(ram, p);
        if (ram[p] == 21) {
            /* EXPECT observes preceding operations but never changes cells. */
            for (k = ram[p + 1]; k < end; ++k)
                if (overlay[k] != ram[p + 3]) return 0;
            continue;
        }
        /* Adding zero leaves the overlay unchanged, but the range still
           participates in conflict detection and is stamped on commit. */
        if (ram[p] == 3 && ram[p + 3] == 0) continue;
        for (k = ram[p + 1]; k < end; ++k)
            overlay[k] = apply_staged_cell(ram, p, overlay[k]);
    }
    return 1;
}

static void stamp_staged_writes(uint8_t *image, const uint8_t *ram,
                                unsigned revision)
{
    unsigned i;
    uint32_t stamped = 0;
    /* EXPECT participates in conflict detection but is not a write.
       EXPECT-only commits advance the revision but do not stamp any keys. */
    for (i = 0; i < ram[R_NOPS]; ++i) {
        unsigned p = R_OPS + 4u * i;
        unsigned k, end;
        if (ram[p] == 21) continue;
        end = staged_end(ram, p);
        for (k = ram[p + 1]; k < end; ++k) {
            uint32_t bit = UINT32_C(1) << k;
            if (!(stamped & bit)) {
                stamp_cell(image, k, revision);
                stamped |= bit;
                /* Once every key is stamped, later writes need no work. */
                if (stamped == UINT32_MAX) return;
            }
        }
    }
}

int32_t ledger_step(const uint8_t *cmd, size_t cmd_len,
                    const uint8_t *disk, size_t disk_len,
                    uint8_t *ram, size_t ram_len,
                    uint8_t *out, size_t out_len)
{
    uint8_t image[IMAGE];
    unsigned op, slot, lo, hi, value, direction, tag, allowed = 0;
    unsigned selector, rev, i;

    /* A size failure must leave both writable buffers untouched. */
    if (cmd_len != FRAME || disk_len != DISK || ram_len != RAM || out_len != RESULT)
        return 1;

    selector = disk[0];
    for (i = 0; i < IMAGE; ++i)
        image[i] = disk[1u + selector * IMAGE + i];
    for (i = 0; i < FRAME; ++i)
        out[i] = 0;
    rev = word(image, D_REV);
    put_word(out, 6, rev);

    op = cmd[0];
    slot = cmd[1];
    lo = cmd[2];
    hi = cmd[3];
    value = cmd[4];
    direction = cmd[5];
    tag = word(cmd, 6);

    /* Validate every supplied field before any logical state can change. */
    switch (op) {
    case 1: case 6: case 15: case 16:
        allowed = (1u << 6) | (1u << 7); break;
    case 2: case 22: allowed = (1u << 2) | (1u << 4); break;
    case 3: case 21: allowed = (1u << 2) | (1u << 3) | (1u << 4); break;
    case 4: allowed = (1u << 2) | (1u << 3); break;
    case 5: allowed = 1u << 2; break;
    case 7: case 14: case 17: case 18: case 19: case 20:
        allowed = 0; break;
    case 8: allowed = 1u << 1; break;
    case 9: case 23: allowed = (1u << 1) | (1u << 6) | (1u << 7); break;
    case 10: allowed = (1u << 1) | (1u << 2) | (1u << 6) | (1u << 7); break;
    case 11: allowed = (1u << 1) | (1u << 2) | (1u << 3) |
                       (1u << 4) | (1u << 6) | (1u << 7); break;
    case 12: allowed = (1u << 1) | (1u << 5); break;
    case 13: allowed = (1u << 1) | (1u << 2) | (1u << 5); break;
    default: out[0] = BAD; return 0;
    }
    for (i = 1; i < FRAME; ++i) {
        if (!(allowed & (1u << i)) && cmd[i] != 0) {
            out[0] = BAD;
            return 0;
        }
    }
    if (((op == 1 || op == 6 || op == 15 || op == 16) && tag == 0) ||
        ((op == 2 || op == 5 || op == 10 || op == 13 || op == 22) && lo >= 32) ||
        ((op == 3 || op == 4 || op == 11 || op == 21) && (lo >= hi || hi > 32)) ||
        ((op == 8 || op == 9 || op == 11 || op == 12 || op == 13 || op == 23) && slot >= 4) ||
        ((op == 12 || op == 13) && direction > 1) ||
        (op == 10 && ((slot >= 4 && slot != 255) || (slot == 255 && tag != 0))) ||
        (op == 11 && ((value >= 4 && value != 255) || (value == 255 && tag != 0)))) {
        out[0] = BAD;
        return 0;
    }

    switch (op) {
    case 1:
        if (ram[R_ACTIVE]) out[0] = BUSY;
        else if (tag <= word(image, D_FLOOR)) out[0] = GONE;
        else if (tag <= word(image, D_HIGH)) out[0] = CONFLICT;
        else {
            ram[R_ACTIVE] = 1;
            put_word(ram, R_ID, tag);
            for (i = 0; i < 32; ++i) ram[R_CAPTURE + i] = image[D_CELLS + i];
            put_word(ram, R_CAPTURE_REV, rev);
            ram[R_NOPS] = 0;
        }
        break;

    case 2: case 3: case 4: case 21:
        if (!ram[R_ACTIVE]) out[0] = MISSING;
        else if (ram[R_NOPS] >= 8) out[0] = FULL;
        else {
            unsigned p = R_OPS + 4u * ram[R_NOPS];
            ram[p] = (uint8_t)op;
            ram[p + 1] = (uint8_t)lo;
            ram[p + 2] = (uint8_t)hi;
            ram[p + 3] = (uint8_t)value;
            ++ram[R_NOPS];
        }
        break;

    case 5:
        if (!ram[R_ACTIVE]) out[0] = MISSING;
        else {
            uint8_t v = staged_value(ram, lo, ram[R_CAPTURE + lo]);
            if (v) { out[1] = (uint8_t)lo; out[2] = v; }
            else out[0] = MISSING;
        }
        break;

    case 6: {
        unsigned n = image[D_NRECEIPTS];
        if (tag <= word(image, D_FLOOR)) { out[0] = GONE; break; }
        for (i = 0; i < n; ++i) {
            unsigned p = D_RECEIPTS + 4u * i;
            unsigned id = word(image, p);
            if (id == tag) {
                put_word(out, 4, tag);
                put_word(out, 8, word(image, p + 2));
                return 0;
            }
            /* Retained receipt IDs are strictly increasing. */
            if (id > tag) break;
        }
        if (!ram[R_ACTIVE] || word(ram, R_ID) != tag || !ram[R_NOPS]) {
            out[0] = MISSING;
            break;
        }
        if (n >= 8 || rev == 65535u) { out[0] = FULL; break; }
        /* Check every accessed key, including EXPECT ranges, before evaluating
           the ordered overlay. Versions detect writes even if values changed back. */
        if (!staged_versions_current(image, ram)) {
            out[0] = CONFLICT;
            return 0;
        }
        /* Start from current durable cells so disjoint intervening writes survive.
           The image is private scratch until publication; a failed predicate
           leaves durable and volatile logical state unchanged. Any partial
           overlay in the image is discarded on that failure. */
        if (!apply_staged_overlay(image + D_CELLS, ram)) {
            out[0] = CONFLICT;
            return 0;
        }
        ++rev;
        stamp_staged_writes(image, ram, rev);
        record_revision(image, out, rev);
        /* BEGIN requires an ID above D_HIGH, and no other operation can
           advance D_HIGH while this transaction is active. Thus appending
           this receipt preserves strictly increasing receipt IDs. */
        put_word(image, D_HIGH, tag);
        put_word(image, D_RECEIPTS + 4u * n, tag);
        put_word(image, D_RECEIPTS + 4u * n + 2, rev);
        image[D_NRECEIPTS] = (uint8_t)(n + 1);
        put_word(out, 4, tag);
        put_word(out, 8, rev);
        publish(out, image, selector);
        /* Only a successful new commit ends its transaction. */
        ram[R_ACTIVE] = 0;
        break;
    }

    case 7:
        if (!ram[R_ACTIVE]) out[0] = MISSING;
        else ram[R_ACTIVE] = 0;
        break;

    case 8: {
        unsigned s = slot_offset(slot), generation = word(image, s);
        if (image[s + 2]) out[0] = BUSY;
        else if (generation == 65535u) out[0] = FULL;
        else {
            ++generation;
            put_word(image, s, generation);
            image[s + 2] = 1;
            for (i = 0; i < 32; ++i) image[s + 3 + i] = image[D_CELLS + i];
            put_word(image, s + 35, word(image, D_HIGH));
            put_word(out, 4, generation);
            publish(out, image, selector);
        }
        break;
    }

    case 9: {
        unsigned s = slot_offset(slot);
        if (!snapshot_current(image, slot, tag)) out[0] = STALE;
        else {
            /* Retain the generation across DROP and restart. */
            image[s + 2] = 0;
            publish(out, image, selector);
        }
        break;
    }

    case 10: {
        uint8_t v;
        if (slot == 255) v = image[D_CELLS + lo];
        else {
            unsigned s = slot_offset(slot);
            if (!snapshot_current(image, slot, tag)) { out[0] = STALE; break; }
            v = image[s + 3 + lo];
        }
        if (v) { out[1] = (uint8_t)lo; out[2] = v; }
        else out[0] = MISSING;
        break;
    }

    case 11: {
        unsigned c = cursor_offset(slot);
        if (value != 255) {
            if (!snapshot_current(image, value, tag)) { out[0] = STALE; break; }
        }
        ram[c] = 1;
        ram[c + 1] = (uint8_t)value;
        put_word(ram, c + 2, tag);
        put_word(ram, c + 4, rev);
        ram[c + 6] = (uint8_t)lo;
        ram[c + 7] = (uint8_t)hi;
        ram[c + 8] = UNSET;
        ram[c + 9] = 0;
        break;
    }

    case 12: case 13: {
        unsigned c = cursor_offset(slot);
        uint8_t *cursor = ram + c;
        int k, lower, upper, step;
        if (!cursor[0]) { out[0] = MISSING; break; }
        if (!cursor_current(image, cursor)) { out[0] = STALE; break; }
        lower = cursor[6];
        upper = cursor[7] - 1;
        step = direction ? -1 : 1;
        if (op == 13) {
            k = (int)lo;
            if (!direction && k < lower) k = lower;
            if (direction && k > upper) k = upper;
        } else if (cursor[8] == AT) {
            k = (int)cursor[9] + step;
        } else if (direction) {
            k = cursor[8] == BEFORE ? lower - 1 : upper;
        } else {
            k = cursor[8] == AFTER ? upper + 1 : lower;
        }
        while (k >= lower && k <= upper) {
            uint8_t v = cursor_cell(image, cursor, (unsigned)k);
            if (v) {
                cursor[8] = AT;
                cursor[9] = (uint8_t)k;
                out[1] = (uint8_t)k;
                out[2] = v;
                break;
            }
            k += step;
        }
        if (k < lower || k > upper) {
            cursor[8] = direction ? BEFORE : AFTER;
            out[0] = MISSING;
        }
        break;
    }

    case 14:
        out[3] = image[D_NRECEIPTS];
        put_word(out, 4, word(image, D_HIGH));
        put_word(out, 8, word(image, D_FLOOR));
        break;

    case 15:
        if (tag <= word(image, D_FLOOR)) { out[0] = GONE; break; }
        for (i = 0; i < image[D_NRECEIPTS]; ++i) {
            unsigned p = D_RECEIPTS + 4u * i;
            unsigned id = word(image, p);
            if (id == tag) {
                put_word(out, 4, tag);
                put_word(out, 8, word(image, p + 2));
                return 0;
            }
            /* Retirement preserves the increasing order of retained IDs. */
            if (id > tag) break;
        }
        out[0] = MISSING;
        break;

    case 16: {
        unsigned target = 0;
        if (tag <= word(image, D_FLOOR) || tag > word(image, D_HIGH)) {
            out[0] = BAD;
            break;
        }
        if (image[D_JOB]) { out[0] = BUSY; break; }
        while (target < image[D_NRECEIPTS] &&
               word(image, D_RECEIPTS + 4u * target) <= tag)
            ++target;
        /* Capture the prefix once; steps do not remove receipts, and commits
           appended during the job have IDs above the cut. */
        image[D_JOB] = 1;
        put_word(image, D_CUT, tag);
        image[D_DONE] = 0;
        image[D_TARGET] = (uint8_t)target;
        publish(out, image, selector);
        break;
    }

    case 17:
        if (!image[D_JOB]) out[0] = MISSING;
        else if (image[D_DONE] < image[D_TARGET]) {
            ++image[D_DONE];
            publish(out, image, selector);
        }
        break;

    case 18: {
        unsigned cut, target, n;
        if (!image[D_JOB]) { out[0] = MISSING; break; }
        if (image[D_DONE] < image[D_TARGET]) { out[0] = BUSY; break; }
        cut = word(image, D_CUT);
        for (i = 0; i < 4; ++i) {
            unsigned s = slot_offset(i);
            unsigned pin = word(image, s + 35);
            if (image[s + 2] && pin != 0 && pin <= cut) break;
        }
        if (i < 4) { out[0] = CONFLICT; break; }
        target = image[D_TARGET];
        n = image[D_NRECEIPTS];
        /* Only the captured prefix is removed; later commits remain retained. */
        for (i = target; i < n; ++i) {
            unsigned j;
            for (j = 0; j < 4; ++j)
                image[D_RECEIPTS + 4u * (i - target) + j] =
                    image[D_RECEIPTS + 4u * i + j];
        }
        image[D_NRECEIPTS] = (uint8_t)(n - target);
        put_word(image, D_FLOOR, cut);
        image[D_JOB] = 0;
        publish(out, image, selector);
        break;
    }

    case 19:
        if (!image[D_JOB]) out[0] = MISSING;
        else {
            image[D_JOB] = 0;
            publish(out, image, selector);
        }
        break;

    case 20:
        if (!image[D_JOB]) out[0] = MISSING;
        else {
            out[3] = image[D_DONE];
            put_word(out, 4, word(image, D_CUT));
            put_word(out, 8, image[D_TARGET]);
        }
        break;

    case 22:
        /* Maintenance publishes a new revision even for a no-op value.  It
           leaves the active transaction's capture and staged operations intact. */
        if (rev == 65535u) { out[0] = FULL; break; }
        ++rev;
        maintenance_cell(image, lo, (uint8_t)value, rev);
        record_revision(image, out, rev);
        publish(out, image, selector);
        break;

    case 23: {
        unsigned s = slot_offset(slot);
        /* Validate the snapshot before changing the private candidate image;
           restoration preserves the snapshot and stamps every live key. */
        if (!snapshot_current(image, slot, tag)) { out[0] = STALE; break; }
        if (rev == 65535u) { out[0] = FULL; break; }
        ++rev;
        for (i = 0; i < 32; ++i)
            maintenance_cell(image, i, image[s + 3 + i], rev);
        record_revision(image, out, rev);
        publish(out, image, selector);
        break;
    }
    }
    return 0;
}
