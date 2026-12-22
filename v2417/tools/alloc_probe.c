/* 正例だけを実行するための確保の観測器。FAIL_AT 番目の確保を失敗させ、最後に未解放が無いことを確かめる。 */
#include <stdio.h>
#include <stdlib.h>
void *__real_malloc(size_t); void __real_free(void *); int __real_main(void);
static void *live[16]; static int n_alloc, n_free, n_live;
void *__wrap_malloc(size_t s)
{
    const char *f = getenv("FAIL_AT");
    if (++n_alloc == (f ? atoi(f) : 0)) return NULL;
    void *p = __real_malloc(s);
    live[n_live++] = p;
    return p;
}
void __wrap_free(void *p)
{
    if (!p) return;
    for (int i = 0; i < n_live; i++)
        if (live[i] == p) { live[i] = live[--n_live]; n_free++; __real_free(p); return; }
    fprintf(stderr, "unknown free\n"); abort();
}
int __wrap_main(void)
{
    int r = __real_main();
    fprintf(stderr, "exit=%d alloc_calls=%d frees=%d live=%d\n", r, n_alloc, n_free, n_live);
    return r || n_live;
}
