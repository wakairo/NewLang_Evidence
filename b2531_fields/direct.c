/* The same functions in C, with the fields used directly. -DHELPERS calls the
 * helpers of helpers.c instead, so that C has as many files as Pank. */
#include "product.h"
#ifdef HELPERS
size_t get_total(const counter *); size_t get_room(const counter *); uint32_t get_key(const counter *);
bool get_closed(const counter *); void set_total(counter *, size_t); void set_room(counter *, size_t);
#else
#define get_total(s) ((s)->total)
#define get_room(s) ((s)->room)
#define get_key(s) ((s)->key)
#define get_closed(s) ((s)->closed)
#define set_total(s, v) ((s)->total = (v))
#define set_room(s, v) ((s)->room = (v))
#endif
size_t read_inside(const counter *s, const uint8_t *text, size_t n)
{ size_t found = 0; for (size_t i = 0; i < n; i++) if (text[i] == get_key(s)) found++; return found; }
size_t read_outside(const counter *s, const uint8_t *text, size_t n)
{ size_t found = 0; uint32_t key = get_key(s); for (size_t i = 0; i < n; i++) if (text[i] == key) found++; return found; }
void write_inside(counter *s, const uint8_t *text, size_t n)
{ for (size_t i = 0; i < n; i++) set_total(s, get_total(s) + text[i]); }
void write_outside(counter *s, const uint8_t *text, size_t n)
{ size_t sum = get_total(s); for (size_t i = 0; i < n; i++) sum += text[i]; set_total(s, sum); }
bool grant(counter *s, size_t n)
{
    if (get_closed(s)) return false;
    size_t room = get_room(s), total = get_total(s);
    if (n > room) return false;
    set_room(s, room - n); set_total(s, total + n);
    return true;
}
