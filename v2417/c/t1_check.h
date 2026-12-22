#include <assert.h>
#include <stdint.h>
/* T1 共通の正例。値は契約の表に対応する。 */
#define MAX_OK ((size_t)2048 + SIZE_MAX / 4)
static void expect(size_t size, int code)
{
    ATTR a;
    INIT(a, 131072, 8192, 7);
    int r = SET(&a, size);
    assert(r == code);
    assert(STACKSIZE(a) == (code ? 131072 : size));
    assert(STACKADDR(a) == (code ? 7 : 0));
    assert(GUARD(a) == 8192);
}
int main(void)
{
    expect(0, 22);
    expect(2047, 22);
    expect(2048, 0);
    expect(MAX_OK, 0);
    expect(MAX_OK + 1, 22);
    return 0;
}
