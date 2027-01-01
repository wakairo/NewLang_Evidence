#include <stdio.h>
#include <stdlib.h>

/* Keep identities outside allocator addresses and independently select failure sites. */
void *__real_malloc(size_t bytes);
void *__real_calloc(size_t count, size_t bytes);
void __real_free(void *address);
void *__wrap_malloc(size_t bytes);
void *__wrap_calloc(size_t count, size_t bytes);
void __wrap_free(void *address);

static void *slots[64];
static unsigned attempts;

static int refusal(unsigned attempt)
{
    const char *mask = getenv("F31_FAIL");
    return mask && (strtoul(mask, NULL, 0) & (1UL << (attempt - 1)));
}

static unsigned next_attempt(void)
{
    if (++attempts >= sizeof(slots) / sizeof(slots[0]) ||
        attempts >= sizeof(unsigned long) * 8) {
        fputs("allocation trace exhausted\n", stderr);
        abort();
    }
    return attempts;
}

static void check_live(void)
{
    for (unsigned i = 1; i <= attempts; ++i)
        if (slots[i] != NULL) {
            fprintf(stderr, "live allocation %u at exit\n", i);
            _Exit(90);
        }
}

void *__wrap_malloc(size_t bytes)
{
    const unsigned site = next_attempt();
    if (site == 1 && atexit(check_live) != 0)
        abort();
    void *address = refusal(site) ? NULL : __real_malloc(bytes);
    slots[site] = address;
    printf("%c%u:%zu ", address ? 'A' : 'N', site, bytes);
    return address;
}

void *__wrap_calloc(size_t count, size_t bytes)
{
    const unsigned site = next_attempt();
    if (site == 1 && atexit(check_live) != 0)
        abort();
    void *address = refusal(site) ? NULL : __real_calloc(count, bytes);
    slots[site] = address;
    printf("%c%u:%zux%zu ", address ? 'A' : 'N', site, count, bytes);
    return address;
}

void __wrap_free(void *address)
{
    for (unsigned i = 1; address && i <= attempts; ++i)
        if (slots[i] == address) {
            slots[i] = NULL;
            printf("F%u ", i);
            __real_free(address);
            return;
        }
    fputs("free without live identity\n", stderr);
    abort();
}
