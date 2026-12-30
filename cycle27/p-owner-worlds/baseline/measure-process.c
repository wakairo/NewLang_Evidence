#define _DEFAULT_SOURCE
#include <errno.h>
#include <stdio.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static long long micros(struct timeval stamp)
{
    return (long long)stamp.tv_sec * 1000000 + stamp.tv_usec;
}

int main(int argc, char **argv)
{
    struct timespec start, end;
    if (argc < 2 || clock_gettime(CLOCK_MONOTONIC, &start) != 0)
        return 125;
    pid_t child = fork();
    if (child < 0)
        return 125;
    if (child == 0) {
        execv(argv[1], argv + 1);
        _exit(127);
    }
    int status;
    struct rusage usage;
    pid_t waited;
    do {
        waited = wait4(child, &status, 0, &usage);
    } while (waited < 0 && errno == EINTR);
    if (waited != child || clock_gettime(CLOCK_MONOTONIC, &end) != 0)
        return 125;
    const long long elapsed = (long long)(end.tv_sec - start.tv_sec) * 1000000 +
                              (end.tv_nsec - start.tv_nsec) / 1000;
    fprintf(stderr, "@measurement\t%lld\t%lld\t%lld\t%ld\n", elapsed,
            micros(usage.ru_utime), micros(usage.ru_stime), usage.ru_maxrss);
    return WIFEXITED(status) ? WEXITSTATUS(status) : 128 + WTERMSIG(status);
}
