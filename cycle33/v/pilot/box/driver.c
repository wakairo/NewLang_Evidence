#include <errno.h>
#include <inttypes.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

enum { ARGUMENTS_PER_OPERATION = 6, MAX_OPERATIONS = 16384, MAX_LIVE_ALLOCATIONS = 16384 };
enum { STORAGE_CAPACITY = 8 * 1024 * 1024, FAULT_OPCODE = 12 };
enum { FAULT_NONE, FAULT_ALLOC, FAULT_WRITE, FAULT_COMMIT, FAULT_ACK, FAULT_READ, FAULT_TRUNCATE };
static const uint64_t outside_input = UINT64_MAX;

static uint64_t words[1 + MAX_OPERATIONS * ARGUMENTS_PER_OPERATION];
static size_t words_used;
static size_t operations_entered;
static bool active;
static bool invalid;

static struct {
    uint64_t kind;
    uint64_t role;
    uint64_t remaining;
} fault;

static uint64_t next_role;
static uint64_t next_allocation;
static struct {
    void *address;
    uint64_t identity;
    uint64_t role;
} live[MAX_LIVE_ALLOCATIONS];

static unsigned char storage[STORAGE_CAPACITY];
static size_t storage_end;
static size_t protected_end;
static bool marker_in_operation;

void pilot_main(void);

void *__real_malloc(size_t size);
void *__real_calloc(size_t count, size_t size);
void *__real_realloc(void *address, size_t size);
void __real_free(void *address);

static void invalid_call(const char *what)
{
    invalid = true;
    fprintf(stderr, "PILOT\tviolation\t%s\t%zu\n", what, operations_entered);
}

static bool ready(const char *operation)
{
    if (active && operations_entered != 0)
        return true;
    invalid_call(operation);
    return false;
}

static bool interrupt(uint64_t kind, uint64_t role)
{
    if (fault.kind != kind)
        return false;
    if (kind == FAULT_ALLOC && fault.role != UINT64_MAX) {
        if (fault.role == 0 ? (role != 1 && role != 2) : (fault.role != role))
            return false;
    }
    if (--fault.remaining != 0)
        return false;
    fault.kind = FAULT_NONE;
    return true;
}

uint64_t pilot_get(uint64_t index)
{
    if (!active || index >= words_used) {
        invalid_call("get-index");
        return outside_input;
    }
    return words[(size_t)index];
}

void pilot_control(uint64_t op_index)
{
    if (!active || op_index != operations_entered || op_index >= words[0]) {
        invalid_call("control-order");
        return;
    }
    const size_t start = 1 + operations_entered * ARGUMENTS_PER_OPERATION;
    ++operations_entered;
    marker_in_operation = false;
    fprintf(stderr, "PILOT\tcontrol\t%" PRIu64 "\t%" PRIu64 "\n", op_index, words[start]);
    if (words[start] == FAULT_OPCODE) {
        const uint64_t kind = words[start + 1];
        const uint64_t role = words[start + 2];
        const uint64_t ordinal = words[start + 3];
        if (kind > FAULT_TRUNCATE || (kind != FAULT_ALLOC && role != 0) ||
            (kind == FAULT_NONE ? ordinal != 0 : ordinal == 0) ||
            words[start + 4] != 0 || words[start + 5] != 0) {
            invalid_call("fault-arguments");
            return;
        }
        fault.kind = kind;
        fault.role = role;
        fault.remaining = ordinal;
        fprintf(stderr, "PILOT\tfault\t%" PRIu64 "\t%" PRIu64 "\t%" PRIu64 "\n", kind, role, ordinal);
    }
}

void pilot_out(uint64_t kind, uint64_t a, uint64_t b, uint64_t c)
{
    if (ready("out-before-control"))
        printf("%" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 "\n", kind, a, b, c);
}

void pilot_alloc_role(uint64_t role)
{
    if (ready("role-before-control")) {
        if (role == 0 || role == UINT64_MAX || next_role != 0)
            invalid_call("role-arguments");
        else
            next_role = role;
    }
}

static size_t allocation_slot(const void *address)
{
    for (size_t n = 0; n < MAX_LIVE_ALLOCATIONS; ++n)
        if (live[n].address == address)
            return n;
    return MAX_LIVE_ALLOCATIONS;
}

static void allocation(const char *method, uint64_t role, void *address, size_t count,
                       size_t size, uint64_t replaced, bool faulted)
{
    const uint64_t attempt = ++next_allocation;
    if (address != NULL) {
        const size_t slot = allocation_slot(NULL);
        if (slot == MAX_LIVE_ALLOCATIONS) {
            invalid_call("observer-capacity");
            return;
        }
        live[slot].address = address;
        live[slot].identity = attempt;
        live[slot].role = role;
    }
    fprintf(stderr,
            "PILOT\talloc\t%s\t%zu\t%" PRIu64 "\t%" PRIu64 "\t%zu\t%zu\t%" PRIu64 "\t%d\t%d\n",
            method, operations_entered - 1, attempt, role, count, size, replaced, address != NULL,
            faulted);
}

static uint64_t take_role(void)
{
    const uint64_t role = next_role;
    next_role = 0;
    return role;
}

void *__wrap_malloc(size_t size)
{
    if (!active)
        return __real_malloc(size);
    if (!ready("malloc-before-control"))
        return NULL;
    if (marker_in_operation) {
        invalid_call("allocation-after-marker");
        return NULL;
    }
    const uint64_t role = take_role();
    const bool faulted = interrupt(FAULT_ALLOC, role);
    void *const result = faulted ? NULL : __real_malloc(size);
    allocation("malloc", role, result, 1, size, 0, faulted);
    return result;
}

void *__wrap_calloc(size_t count, size_t size)
{
    if (!active)
        return __real_calloc(count, size);
    if (!ready("calloc-before-control"))
        return NULL;
    if (marker_in_operation) {
        invalid_call("allocation-after-marker");
        return NULL;
    }
    const uint64_t role = take_role();
    const bool faulted = interrupt(FAULT_ALLOC, role);
    void *const result = faulted ? NULL : __real_calloc(count, size);
    allocation("calloc", role, result, count, size, 0, faulted);
    return result;
}

void *__wrap_realloc(void *address, size_t size)
{
    if (!active)
        return __real_realloc(address, size);
    if (!ready("realloc-before-control"))
        return NULL;
    if (marker_in_operation) {
        invalid_call("allocation-after-marker");
        return NULL;
    }
    const uint64_t role = take_role();
    const size_t previous = address == NULL ? MAX_LIVE_ALLOCATIONS : allocation_slot(address);
    if (address != NULL && previous == MAX_LIVE_ALLOCATIONS) {
        invalid_call("realloc-untracked");
        return NULL;
    }
    if (size == 0) {
        invalid_call("realloc-zero-use-free");
        return NULL;
    }
    const uint64_t replaced = address == NULL ? 0 : live[previous].identity;
    const bool faulted = interrupt(FAULT_ALLOC, role);
    void *const result = faulted ? NULL : __real_realloc(address, size);
    if (result != NULL && replaced != 0)
        live[previous].address = NULL;
    allocation("realloc", role, result, 1, size, replaced, faulted);
    return result;
}

void __wrap_free(void *address)
{
    if (!active) {
        __real_free(address);
        return;
    }
    if (address == NULL)
        return;
    if (!ready("free-before-control"))
        return;
    const size_t slot = allocation_slot(address);
    if (slot == MAX_LIVE_ALLOCATIONS) {
        invalid_call("free-untracked");
        return;
    }
    fprintf(stderr, "PILOT\tfree\t%zu\t%" PRIu64 "\t%" PRIu64 "\n", operations_entered - 1,
            live[slot].identity, live[slot].role);
    live[slot].address = NULL;
    __real_free(address);
}

static void storage_event(const char *method, uint64_t index, uint64_t value, uint64_t result,
                          bool faulted)
{
    fprintf(stderr, "PILOT\tstorage\t%s\t%zu\t%" PRIu64 "\t%" PRIu64 "\t%" PRIu64 "\t%d\n",
            method, operations_entered - 1, index, value, result, faulted);
}

uint64_t pilot_storage_len(void)
{
    if (!ready("storage-len-before-control"))
        return outside_input;
    storage_event("len", 0, 0, storage_end, false);
    return storage_end;
}

uint64_t pilot_storage_read(uint64_t index)
{
    if (!ready("storage-read-before-control"))
        return outside_input;
    const bool faulted = interrupt(FAULT_READ, 0);
    const uint64_t result = faulted || index >= storage_end ? outside_input : storage[(size_t)index];
    storage_event("read", index, 0, result, faulted);
    return result;
}

uint64_t pilot_storage_write(uint64_t index, uint64_t byte)
{
    if (!ready("storage-write-before-control"))
        return 0;
    const bool faulted = interrupt(FAULT_WRITE, 0);
    bool stored = false;
    if (index < protected_end) {
        invalid_call("storage-write-confirmed");
    } else if (byte > UINT8_MAX || index > storage_end) {
        invalid_call("storage-write-arguments");
    } else if (!faulted && index < STORAGE_CAPACITY) {
        storage[(size_t)index] = (unsigned char)byte;
        if (index == storage_end)
            ++storage_end;
        stored = true;
    }
    storage_event("write", index, byte, stored, faulted);
    return stored;
}

uint64_t pilot_storage_truncate(uint64_t end)
{
    if (!ready("storage-truncate-before-control"))
        return 0;
    const bool faulted = interrupt(FAULT_TRUNCATE, 0);
    bool truncated = false;
    if (end < protected_end) {
        invalid_call("storage-truncate-confirmed");
    } else if (end > storage_end) {
        invalid_call("storage-truncate-arguments");
    } else if (!faulted) {
        storage_end = (size_t)end;
        truncated = true;
    }
    storage_event("truncate", end, 0, truncated, faulted);
    return truncated;
}

uint64_t pilot_storage_commit(uint64_t index, uint64_t marker)
{
    if (!ready("storage-commit-before-control"))
        return 0;
    const bool before = interrupt(FAULT_COMMIT, 0);
    uint64_t result = 0;
    if (index != storage_end || marker > UINT8_MAX) {
        invalid_call("storage-commit-arguments");
    } else if (!before && index < STORAGE_CAPACITY) {
        storage[(size_t)index] = (unsigned char)marker;
        protected_end = ++storage_end;
        marker_in_operation = true;
        result = interrupt(FAULT_ACK, 0) ? 2 : 1;
    }
    storage_event("commit", index, marker, result, before || result == 2);
    return result;
}

static bool read_words(void)
{
    static char line[sizeof words / sizeof words[0] * 21 + 4];
    if (fgets(line, sizeof line, stdin) == NULL)
        return false;
    const char *cursor = line;
    while (*cursor != '\0' && *cursor != '\n') {
        while (*cursor == ' ' || *cursor == '\t')
            ++cursor;
        if (*cursor == '\n')
            break;
        if (*cursor < '0' || *cursor > '9' || words_used == sizeof words / sizeof words[0])
            return false;
        char *end;
        errno = 0;
        const uintmax_t value = strtoumax(cursor, &end, 10);
        if (errno == ERANGE || value > UINT64_MAX || (*end != ' ' && *end != '\t' && *end != '\n'))
            return false;
        words[words_used++] = (uint64_t)value;
        cursor = end;
    }
    return *cursor == '\n' && cursor[1] == '\0' && getchar() == EOF && words_used != 0 &&
           words[0] <= MAX_OPERATIONS && words_used == 1 + (size_t)words[0] * ARGUMENTS_PER_OPERATION;
}

int main(void)
{
    setvbuf(stdout, NULL, _IONBF, 0);
    setvbuf(stderr, NULL, _IONBF, 0);
    if (!read_words()) {
        invalid_call("host-input");
        return 4;
    }
    active = true;
    pilot_main();
    active = false;
    if (operations_entered != words[0])
        invalid_call("missing-control");
    if (next_role != 0)
        invalid_call("unconsumed-role");
    for (size_t n = 0; n < MAX_LIVE_ALLOCATIONS; ++n) {
        if (live[n].address == NULL)
            continue;
        fprintf(stderr, "PILOT\tlive\t%" PRIu64 "\t%" PRIu64 "\n", live[n].identity, live[n].role);
        /* Do not keep a root which makes a leaked allocation appear reachable to LSan. */
        live[n].address = NULL;
    }
    fprintf(stderr, "PILOT\tend\t%zu\t%zu\t%" PRIu64 "\n", storage_end, protected_end,
            fault.remaining);
    return invalid ? 4 : 0;
}
