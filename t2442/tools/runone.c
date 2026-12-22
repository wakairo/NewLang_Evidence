/* 1回実行して wall秒 / user+sys秒 / 最大RSS(KiB) / 終了codeを出す。
   親が小さいので、親のRSSが子のru_maxrssに混ざらない。 */
#define _GNU_SOURCE
#include <fcntl.h>
#include <stdio.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
int main(int c, char **v) {
    struct timespec a, b; struct rusage u; int s;
    if (c < 2) return 2;
    clock_gettime(CLOCK_MONOTONIC, &a);
    pid_t p = fork();
    if (p < 0) return 2;
    if (!p) { int d = open("/dev/null", O_WRONLY); dup2(d, 1); dup2(d, 2); execv(v[1], v + 1); _exit(127); }
    wait4(p, &s, 0, &u);
    clock_gettime(CLOCK_MONOTONIC, &b);
    printf("%.6f\t%.6f\t%ld\t%d\n", (b.tv_sec - a.tv_sec) + (b.tv_nsec - a.tv_nsec) / 1e9,
        u.ru_utime.tv_sec + u.ru_stime.tv_sec + (u.ru_utime.tv_usec + u.ru_stime.tv_usec) / 1e6,
        u.ru_maxrss, WIFEXITED(s) ? WEXITSTATUS(s) : 128 + WTERMSIG(s));
    return 0;
}
