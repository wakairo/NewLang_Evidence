#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>

void *__real_calloc(size_t count, size_t size);
void __real_free(void *ptr);

static void *live[2];
static unsigned calls;
static unsigned releases;

void *__wrap_calloc(size_t count, size_t size)
{
    unsigned call = ++calls;
    if (call > 2U)
        abort();

    const char *fail_second = getenv("PANK_TEST_FAIL_SECOND");
    bool fail = fail_second != NULL && fail_second[0] == '1' && call == 2U;
    void *result = fail ? NULL : __real_calloc(count, size);
    live[call - 1U] = result;
    printf("allocate %u %zu %s\n", call, count * size, result ? "success" : "failure");
    return result;
}

void __wrap_free(void *ptr)
{
    if (ptr == NULL)
        abort();
    for (unsigned i = 0; i < 2U; i++) {
        if (live[i] == ptr) {
            live[i] = NULL;
            releases++;
            printf("release %u\n", i + 1U);
            __real_free(ptr);
            return;
        }
    }
    abort();
}

int m30_generated_main(void);

int main(void)
{
    const int status = m30_generated_main();
    if (live[0] != NULL || live[1] != NULL)
        abort();
    printf("total %u allocations %u releases\n", calls, releases);
    return status;
}
