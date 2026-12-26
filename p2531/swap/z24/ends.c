/* What a reader sees at the end, with no data yet, with a part, and on an error. */
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include "zlib.h"
static void say(const char *what, gzFile f, int got, const char *buf)
{
    int code;
    const char *m = gzerror(f, &code);
    printf("%s: %d \"%.*s\" eof %d code %d %s\n", what, got, got > 0 && got < 20 ? got : 0, buf, gzeof(f), code, m);
}
int main(void)
{
    static char buf[100000];
    int p[2];
    gzFile f;
    /* no data yet, then a part, then the end; both the small and the large read */
    for (int large = 0; large < 2; ++large) {
        const unsigned n = large ? sizeof(buf) : 100;
        if (pipe(p)) return 1;
        fcntl(p[0], F_SETFL, O_NONBLOCK);
        f = gzdopen(p[0], "rb");
        say("none", f, gzread(f, buf, n), buf);
        gzclearerr(f);
        if (write(p[1], "plain text", 10) != 10) return 1;
        say("part", f, gzread(f, buf, n), buf);
        gzclearerr(f);
        if (write(p[1], "more", 4) != 4) return 1;
        say("more", f, gzread(f, buf, n), buf);
        gzclearerr(f);
        close(p[1]);
        say("end", f, gzread(f, buf, n), buf);
        gzclose(f);
    }
    /* an error: the descriptor is a directory */
    f = gzdopen(open("/", O_RDONLY), "rb");
    say("error", f, gzread(f, buf, 10), buf);
    gzclose(f);
    /* a long plain file, read in both ways, and a compressed one */
    for (int plain = 0; plain < 2; ++plain) {
        unsigned long sum = 0;
        int got, n = 0;
        f = gzopen("ends.tmp", plain ? "wbT" : "wb");
        for (int i = 0; i < 70000; ++i) gzprintf(f, "%d\n", i);
        gzclose(f);
        f = gzopen("ends.tmp", "rb");
        while ((got = gzread(f, buf, ++n % 3 ? sizeof(buf) : 77)) > 0) sum = crc32(sum, (Bytef *)buf, (uInt)got);
        printf("file %d %lx eof %d\n", plain, sum, gzeof(f));
        gzclose(f);
    }
    unlink("ends.tmp");
    return 0;
}
