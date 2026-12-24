/* FAIL_ONLY では失敗だけを起こし、記録しない（サニタイザの漏れ検出を妨げないため）。
 * FAIL="3,5" で3回目と5回目の malloc を失敗させ、確保と解放の順を標準エラーへ出す。stdio の確保は数えない。 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
void *__real_malloc(size_t);
void __real_free(void *);
void *__wrap_malloc(size_t);
void __wrap_free(void *);
#ifndef FAIL_ONLY
static void *live[1 << 16];
#endif
static int count;
void *__wrap_malloc(size_t size)
{
    char want[16], list[4096];
    const char *fail = getenv("FAIL");
    if (++count >= 1 << 16)
        abort();
    snprintf(want, sizeof want, ",%d,", count);
    snprintf(list, sizeof list, ",%s,", fail ? fail : "");
    if (strstr(list, want)) {
#ifndef FAIL_ONLY
        fprintf(stderr, "N%d ", count);
#endif
        return NULL;
    }
#ifdef FAIL_ONLY
    return __real_malloc(size);
#else
    fprintf(stderr, "A%d ", count);
    return live[count] = __real_malloc(size);
#endif
}
void __wrap_free(void *memory)
{
#ifndef FAIL_ONLY
    for (int i = count; memory && i > 0; --i)
        if (live[i] == memory) {
            live[i] = NULL;
            fprintf(stderr, "F%d ", i);
            break;
        }
#endif
    __real_free(memory);
}
