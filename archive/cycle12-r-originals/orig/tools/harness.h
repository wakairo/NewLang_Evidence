#ifndef R12_HARNESS_H
#define R12_HARNESS_H
#ifndef _DEFAULT_SOURCE
#define _DEFAULT_SOURCE
#endif
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/wait.h>
#include <unistd.h>
static int failures;
#define EQ(got, want) do { long long g_ = (long long)(got), w_ = (long long)(want); \
    if (g_ != w_) { failures++; printf("FAIL %s:%d %s got=%lld want=%lld\n", __FILE__, __LINE__, #got, g_, w_); } } while (0)
/* Shared page: a write by the stopped child stays visible to the parent. */
static unsigned char *shared_page(void) {
    static unsigned char *page;
    if (!page) {
        void *p = mmap(NULL, 4096, PROT_READ | PROT_WRITE, MAP_SHARED | MAP_ANONYMOUS, -1, 0);
        if (p == MAP_FAILED) { perror("mmap"); _exit(3); }
        page = p;
    }
    memset(page, 0, 4096);
    return page;
}
__attribute__((unused)) static void expect_trap(const char *id, const char *wanted, void (*call)(void)) {
    static unsigned char before[4096];
    unsigned char *page = shared_page();
    memset(page, 0x5a, 4096);
    memcpy(before, page, 4096);
    fflush(stdout);
    fprintf(stderr, "TRAP-BEGIN %s wanted=%s\n", id, wanted);
    fflush(stderr);
    pid_t child = fork();
    if (child < 0) { perror("fork"); _exit(3); }
    if (child == 0) { call(); _exit(77); }
    int status = 0;
    if (waitpid(child, &status, 0) != child) { perror("waitpid"); _exit(3); }
    fprintf(stderr, "\nTRAP-END %s signal=%d exit=%d\n", id, WIFSIGNALED(status) ? WTERMSIG(status) : 0,
            WIFEXITED(status) ? WEXITSTATUS(status) : -1);
    fflush(stderr);
    if (WIFEXITED(status) && (WEXITSTATUS(status) == 77 || WEXITSTATUS(status) == 0)) {
        failures++; printf("FAIL %s returned instead of stopping\n", id);
    }
    if (memcmp(before, page, 4096) != 0) { failures++; printf("FAIL %s wrote before stopping\n", id); }
}
#define FINISH() do { printf("failures=%d\n", failures); return failures ? 1 : 0; } while (0)
#endif
