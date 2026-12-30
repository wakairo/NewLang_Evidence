/* C counterpart of the G10 pathname aggregation workload. */
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>

#ifndef SCAN
#define SCAN 0
#endif

typedef struct {
    const uint8_t *data;
    size_t size;
} Bytes;

typedef struct {
    size_t start;
    size_t size;
} Word;

typedef struct {
    Word path;
    uint32_t status;
    uint64_t bytes;
} Request;

typedef struct {
    bool used;
    uint32_t hash;
    Word path;
    uint64_t hits;
    uint64_t bytes;
} Slot;

typedef struct {
    Slot *slots;
    size_t capacity;
    size_t paths;
    uint64_t other_hits;
    uint64_t other_bytes;
} Table;

typedef struct {
    uint64_t lines;
    uint64_t broken;
    uint64_t status[5];
} Totals;

static uint64_t plus(uint64_t left, uint64_t right)
{
    return left <= UINT64_MAX - right ? left + right : UINT64_MAX;
}

static uint32_t hash_of(Bytes text)
{
    uint32_t hash = 5381;
    for (size_t i = 0; i < text.size; ++i)
        hash = hash * UINT32_C(33) + text.data[i];
    return hash;
}

static bool same_text(Bytes left, Bytes right)
{
    if (left.size != right.size)
        return false;
    for (size_t i = 0; i < left.size; ++i)
        if (left.data[i] != right.data[i])
            return false;
    return true;
}

static bool path_is(Bytes text, Slot slot, Bytes path)
{
    Word saved = slot.path;
    return saved.start <= text.size && saved.size <= text.size - saved.start &&
           same_text((Bytes){text.data + saved.start, saved.size}, path);
}

static Slot *find_place(const Table *table, Bytes text, Bytes path, uint32_t hash)
{
    if (!table->capacity)
        return NULL;
    size_t at = SCAN ? 0 : hash % table->capacity;
    for (size_t tried = 0; tried < table->capacity; ++tried) {
        Slot *slot = &table->slots[at];
        if (!slot->used || ((SCAN || slot->hash == hash) && path_is(text, *slot, path)))
            return slot;
        if (++at == table->capacity)
            at = 0;
    }
    return NULL;
}

static void count_path(Table *table, Bytes text, Request request)
{
    Word word = request.path;
    if (word.start > text.size || word.size > text.size - word.start)
        return;
    Bytes path = {text.data + word.start, word.size};
    uint32_t hash = hash_of(path);
    Slot *slot = find_place(table, text, path, hash);
    if (!slot) {
        table->other_hits = plus(table->other_hits, 1);
        table->other_bytes = plus(table->other_bytes, request.bytes);
    } else if (slot->used) {
        slot->hits = plus(slot->hits, 1);
        slot->bytes = plus(slot->bytes, request.bytes);
    } else {
        *slot = (Slot){true, hash, word, 1, request.bytes};
        ++table->paths;
    }
}

static bool next_word(Bytes line, size_t from, Word *word)
{
    while (from < line.size && line.data[from] == ' ')
        ++from;
    if (from == line.size)
        return false;
    size_t end = from;
    while (end < line.size && line.data[end] != ' ')
        ++end;
    *word = (Word){from, end - from};
    return true;
}

static bool word_after(Bytes line, Word previous, Word *word)
{
    return previous.start <= line.size && previous.size <= line.size - previous.start &&
           next_word(line, previous.start + previous.size, word);
}

static bool number(Bytes text, uint64_t *value)
{
    if (!text.size || text.size > 18)
        return false;
    *value = 0;
    for (size_t i = 0; i < text.size; ++i) {
        uint8_t digit = text.data[i];
        if (digit < '0' || digit > '9' || *value > UINT64_C(100000000000000000))
            return false;
        *value = *value * 10 + (digit - '0');
    }
    return true;
}

static bool word_number(Bytes line, Word word, uint64_t *value)
{
    return word.start <= line.size && word.size <= line.size - word.start &&
           number((Bytes){line.data + word.start, word.size}, value);
}

static bool parse_request(Bytes line, size_t line_start, Request *request)
{
    Word address, method, path, status_word, bytes_word;
    uint64_t status, bytes;
    if (!next_word(line, 0, &address) || !word_after(line, address, &method) ||
        !word_after(line, method, &path) || !word_after(line, path, &status_word) ||
        !word_after(line, status_word, &bytes_word) ||
        !word_number(line, status_word, &status) || status < 100 || status > 599 ||
        !word_number(line, bytes_word, &bytes) || path.start > SIZE_MAX - line_start)
        return false;
    *request = (Request){{line_start + path.start, path.size}, (uint32_t)status, bytes};
    return true;
}

static void raise_counter(uint64_t *counter)
{
    *counter = plus(*counter, 1);
}

static void count_status(Totals *totals, uint32_t status)
{
    raise_counter(&totals->status[status / 100 - 1]);
}

static void count_line(Table *table, Totals *totals, Bytes text, size_t start, size_t end)
{
    if (start > end || end > text.size)
        return;
    raise_counter(&totals->lines);
    Request request;
    if (parse_request((Bytes){text.data + start, end - start}, start, &request)) {
        count_status(totals, request.status);
        count_path(table, text, request);
    } else {
        raise_counter(&totals->broken);
    }
}

static void read_log(Table *table, Totals *totals, Bytes text)
{
    size_t start = 0;
    for (size_t end = 0; end < text.size; ++end) {
        if (text.data[end] == '\n') {
            count_line(table, totals, text, start, end);
            start = end + 1;
        }
    }
    if (start < text.size)
        count_line(table, totals, text, start, text.size);
}

size_t run(const uint8_t *text, size_t size, size_t slots)
{
    Slot *entries = calloc(slots, sizeof(*entries));
    if (!entries)
        return 0;
    Table table = {entries, slots, 0, 0, 0};
    Totals totals = {0};
    read_log(&table, &totals, (Bytes){text, size});
    free(entries);
    return table.paths;
}
