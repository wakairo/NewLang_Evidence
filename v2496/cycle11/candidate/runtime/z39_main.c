/* 同上。空きが足りない時は assert で止まることを、子プロセスで見る */
#include <stdio.h>
#include <unistd.h>
#include <sys/wait.h>
typedef struct { unsigned char *pending_buf; unsigned long pending; unsigned short bi_buf; int bi_valid; } deflate_state;
void bi_flush(deflate_state *s);
int main(void)
{
    unsigned long n = 0, bad = 0, stops = 0, wrong = 0;
    size_t sizes[] = {0, 1, 2, 3, 4, 5, 9, 1000, 65536};
    for (int q = 0; q < 9; q++) for (int v = 0; v <= 16; v++) for (int e = 0; e < 4; e++) {
        if (sizes[q] < (size_t)e) continue;
        volatile size_t vs = sizes[q]; size_t at = vs - (size_t)e, need = v == 16 ? 2 : v >= 8;
        unsigned char *a = calloc(vs + 1, 1), *b = calloc(vs + 1, 1);
        nl_write_span_type_6 d = {b, vs};
        if (need > (size_t)e) {
            fflush(stdout);
            pid_t p = fork();
            if (!p) { close(2); nl_fn_12(vs, at, v, 0xBEEF, d); _exit(0); }
            int st; waitpid(p, &st, 0); stops++; wrong += !(WIFSIGNALED(st) && WTERMSIG(st) == SIGABRT);
        } else {
            deflate_state s = {a, at, 0xBEEF, v}; bi_flush(&s);
            size_t got = nl_fn_12(vs, at, v, 0xBEEF, d);
            n++; bad += got != s.pending || memcmp(a, b, vs + 1) != 0;
        }
        free(a); free(b);
    }
    printf("z39 runtime same %lu of %lu, full buffer stops %lu of %lu\n", n - bad, n, stops - wrong, stops);
    return bad || wrong;
}
