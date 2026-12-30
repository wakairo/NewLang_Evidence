#include <errno.h>
#include <inttypes.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int32_t run_index(const uint8_t *commands, size_t n, uint8_t *results,
                  size_t cap);
void *__real_calloc(size_t count, size_t size);
void __real_free(void *pointer);
void *__wrap_calloc(size_t count, size_t size);
void __wrap_free(void *pointer);

enum { BUFFER_BYTES = 1280, GUARD_BYTES = 16, MAX_ATTEMPTS = 512, MAX_EVENTS = 1024 };

typedef struct {
    bool allocation;
    bool success;
    size_t id;
    size_t bytes;
} Event;

static void *live[MAX_ATTEMPTS + 1];
static Event events[MAX_EVENTS];
static size_t attempt_count, event_count, fail_at;

static void remember(Event event)
{
    if (event_count == MAX_EVENTS) {
        fputs("allocation trace is full\n", stderr);
        exit(2);
    }
    events[event_count++] = event;
}

void *__wrap_calloc(size_t count, size_t size)
{
    if (attempt_count == MAX_ATTEMPTS || (size && count > SIZE_MAX / size)) {
        fputs("allocation request exceeds trace bounds\n", stderr);
        exit(2);
    }
    const size_t attempt = ++attempt_count;
    void *pointer = attempt == fail_at ? NULL : __real_calloc(count, size);
    live[attempt] = pointer;
    remember((Event){true, pointer != NULL, attempt, count * size});
    return pointer;
}

void __wrap_free(void *pointer)
{
    size_t owner = 0;
    for (size_t i = 1; pointer && i <= attempt_count; ++i) {
        if (live[i] == pointer) {
            owner = i;
            live[i] = NULL;
            break;
        }
    }
    remember((Event){.id = owner});
    if (owner)
        __real_free(pointer);
}

static int digit(char ch)
{
    if (ch >= '0' && ch <= '9')
        return ch - '0';
    if (ch >= 'a' && ch <= 'f')
        return ch - 'a' + 10;
    return -1;
}

static bool decode(const char *hex, uint8_t *bytes, size_t *count)
{
    const size_t length = strlen(hex);
    if (length % 2 || length / 2 > BUFFER_BYTES)
        return false;
    *count = length / 2;
    for (size_t i = 0; i < *count; ++i) {
        const int high = digit(hex[2 * i]);
        const int low = digit(hex[2 * i + 1]);
        if (high < 0 || low < 0)
            return false;
        bytes[i] = (uint8_t)((high << 4) | low);
    }
    return true;
}

static bool guard_matches(const uint8_t *guard)
{
    for (size_t i = 0; i < GUARD_BYTES; ++i) {
        if (guard[i] != 0xDA)
            return false;
    }
    return true;
}

int main(int argc, char **argv)
{
    if (argc != 4)
        return 2;
    char *end = NULL;
    errno = 0;
    const uintmax_t position = strtoumax(argv[1], &end, 10);
    if (errno || end == argv[1] || *end || position > MAX_ATTEMPTS)
        return 2;
    fail_at = (size_t)position;

    uint8_t commands[BUFFER_BYTES] = {0}, input_before[BUFFER_BYTES];
    uint8_t output[BUFFER_BYTES + 2 * GUARD_BYTES];
    uint8_t *results = output + GUARD_BYTES;
    size_t n, cap;
    memset(output, 0xDA, sizeof(output));
    if (!decode(argv[2], commands, &n) || !decode(argv[3], results, &cap))
        return 2;
    memcpy(input_before, commands, sizeof(commands));

    const int32_t status = run_index(commands, n, results, cap);
    const bool input_matches = memcmp(input_before, commands, sizeof(commands)) == 0;
    const bool guards_match = guard_matches(output) && guard_matches(results + cap);
    size_t outstanding = 0;
    for (size_t i = 1; i <= attempt_count; ++i)
        outstanding += live[i] != NULL;

    printf("{\"status\":%" PRId32 ",\"input_matches\":%s,\"guards_match\":%s,"
           "\"outstanding\":%zu,\"results\":\"",
           status, input_matches ? "true" : "false",
           guards_match ? "true" : "false", outstanding);
    for (size_t i = 0; i < cap; ++i)
        printf("%02x", (unsigned int)results[i]);
    fputs("\",\"trace\":[", stdout);
    for (size_t i = 0; i < event_count; ++i) {
        const Event event = events[i];
        if (i)
            putchar(',');
        if (event.allocation)
            printf("[\"calloc\",%zu,%zu,%s]", event.id, event.bytes,
                   event.success ? "true" : "false");
        else
            printf("[\"free\",%zu]", event.id);
    }
    puts("]}");
    return 0;
}
