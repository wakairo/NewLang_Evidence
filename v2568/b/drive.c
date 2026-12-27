/* 試験の入口。要求の中身を知らない。答えはファイルから読む。
     drive CASES FIRST PROGRESS    CASES の FIRST 番目から流す。食い違いは1行ずつ書き、いま流している番号を PROGRESS に残す
     （答えを決めない件は、返した答えを ANSWER の行に書く）
     drive -time CASES REPEAT      CASES の1つずつの、1回あたりの時間（ナノ秒）と、確保した最大のバイト数
   1件：u64 が6つ（n、cap、何回目の確保を失敗させるか（0は無し）、答えを決めるか、返す数、出力の長さ）、入力、出力 */
#include "run.h"
#include <fcntl.h>
#include <malloc.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

static long asked, fail_at, live;
static bool failed, on;
static size_t bytes, peak;
void *__real_malloc(size_t); void *__real_calloc(size_t, size_t); void *__real_realloc(void *, size_t); void __real_free(void *);
void *__real_aligned_alloc(size_t, size_t);

static bool deny(void) { if (on && ++asked == fail_at) return failed = true; return false; }
static void *got(void *p) {
    if (on && p) { live++; bytes += malloc_usable_size(p); if (bytes > peak) peak = bytes; }
    return p;
}
static void lost(void *p) { if (on && p) { live--; bytes -= malloc_usable_size(p); } }
void *__wrap_malloc(size_t n) { return deny() ? NULL : got(__real_malloc(n)); }
void *__wrap_calloc(size_t n, size_t m) { return deny() ? NULL : got(__real_calloc(n, m)); }
void *__wrap_aligned_alloc(size_t a, size_t n) { return deny() ? NULL : got(__real_aligned_alloc(a, n)); }
void *__wrap_realloc(void *p, size_t n) {
    if (deny()) return NULL;
    size_t old = p ? malloc_usable_size(p) : 0;
    void *q = __real_realloc(p, n);
    if (!q && n) return NULL;
    if (on && p) { live--; bytes -= old; }
    return got(q);
}
void __wrap_free(void *p) { lost(p); __real_free(p); }

static uint8_t *file; static size_t size;
static void load(const char *name) {
    FILE *f = fopen(name, "rb");
    if (!f) { perror(name); exit(2); }
    fseek(f, 0, SEEK_END); size = (size_t)ftell(f); rewind(f);
    file = __real_malloc(size + 1);
    if (fread(file, 1, size, f) != size) exit(2);
    fclose(f);
}

int main(int argc, char **argv) {
    if (argc != 4) return 2;
    bool timing = !strcmp(argv[1], "-time");
    long first = timing ? 0 : atol(argv[2]), repeat = timing ? atol(argv[3]) : 1;
    load(argv[timing ? 2 : 1]);
    int progress = timing ? -1 : open(argv[3], O_WRONLY | O_CREAT, 0600);
    long k = 0;
    for (uint8_t *p = file; p < file + size; k++) {
        uint64_t h[6]; memcpy(h, p, sizeof h); p += sizeof h;
        const uint8_t *in0 = p, *want = p + h[0];
        p += h[0] + h[5];
        if (k < first) continue;
        /* ちょうどの大きさで渡す。はみ出しをサニタイザーが見つける */
        uint8_t *in = __real_malloc(h[0]), *out = __real_malloc(h[1]);
        memcpy(in, in0, h[0]); memset(out, 0xAA, h[1]);
        size_t used = 12345;
        if (!timing) {
            char t[24]; int n = snprintf(t, sizeof t, "%-20ld", k);
            if (pwrite(progress, t, (size_t)n, 0) != n) return 2;
            alarm(20);
        }
        asked = live = 0; failed = false; bytes = peak = 0; fail_at = (long)h[2];
        struct timespec a, b; clock_gettime(CLOCK_MONOTONIC, &a);
        int code = 0;
        for (long i = 0; i < repeat; i++) { on = !timing || !i; code = run(in, h[0], out, h[1], &used); on = false; }
        clock_gettime(CLOCK_MONOTONIC, &b);
        if (timing) printf("%.0f %zu\n", ((double)(b.tv_sec - a.tv_sec) * 1e9 + (double)(b.tv_nsec - a.tv_nsec)) / (double)repeat, peak);
        if (live > 0) printf("BAD %ld leak %ld allocations are not freed\n", k, live);
        if (!h[3]) { if (used > h[1]) printf("BAD %ld result used %zu is more than cap\n", k, used); else if (!timing) { printf("ANSWER %d ", code); for (size_t i = 0; i < used; i++) printf("%02x", out[i]); puts(""); } }
        else if (failed && code == 3) { if (used) printf("BAD %ld result returned 3 with used %zu\n", k, used); }
        else if (code != (int)h[4]) printf("BAD %ld result returned %d instead of %d%s\n", k, code, (int)h[4], failed ? " after a failed allocation" : "");
        else if (used != h[5]) printf("BAD %ld result used %zu instead of %zu\n", k, used, (size_t)h[5]);
        else if (memcmp(out, want, used)) { size_t i = 0; while (out[i] == want[i]) i++; printf("BAD %ld result output differs at byte %zu\n", k, i); }
        /* `*used` より後ろは、元のまま。前の行で別の食い違いを書いていても、別に書く */
        if (!timing) for (size_t i = used; i < h[1]; i++) if (out[i] != 0xAA) { printf("BAD %ld result byte %zu of the output, past used %zu, was changed\n", k, i, used); break; }
        fflush(stdout);
        __real_free(in); __real_free(out);
    }
    if (!timing) printf("END %ld\n", k);
    return 0;
}
