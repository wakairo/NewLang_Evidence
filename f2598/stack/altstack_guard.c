/* 信号の処理を別のスタックで受ける。そのスタックにガードページが無いと、処理の中であふれた時に壊す */
#define _GNU_SOURCE
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>
#include "big.h"
static unsigned char *m;
enum { V = 65536, S = 16384 };
static void on(int s) { (void)s; volatile uint64_t r = big(0x5a, 0); (void)r; }
int main(void) {
    m = mmap(0, V + S, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    memset(m, 0x11, V); mprotect(m + V - 4096, 4096, PROT_NONE);
    stack_t a = {.ss_sp = m + V, .ss_size = S};
    sigaltstack(&a, 0);
    struct sigaction h = {.sa_handler = on, .sa_flags = SA_ONSTACK};
    sigaction(SIGUSR1, &h, 0);
    raise(SIGUSR1);
    size_t n = 0;
    for (size_t i = 0; i < V - 4096; ++i) n += m[i] != 0x11;
    printf("returned, bytes changed below the signal stack: %zu\n", n);
}
