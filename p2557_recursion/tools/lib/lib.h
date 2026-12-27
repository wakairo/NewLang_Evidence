/* Generated from l.nl. Change that file, not this one.
 * newlangc 0.1.0 (P0 bootstrap), sources sha256:39bc640539f7bfb450c4691e335833a00da0634efc72413cc2112f58c5d0bd0f
 * --emit-c-library --contracts=check */
#ifndef NEWLANG_EXPORT_lib
#define NEWLANG_EXPORT_lib

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

/* A length counts elements, not bytes.
 *
 * Each call checks the following, prints a diagnostic and stops the program
 * before the function begins, also with --contracts=assume:
 *   1. a pointer is not NULL where NULL stops the program;
 *   2. no range is larger than PTRDIFF_MAX bytes;
 *   3. no range passes the last address;
 *   4. ranges do not overlap where an overlap stops the program;
 *   5. a range that is not empty begins at an address that suits its type.
 *
 * The caller promises the following, which no call can check:
 *   - every range is alive and initialized to its whole length, also where
 *     the function only writes it, and is then writable; each bool in it is
 *     0 or 1;
 *   - a const char * has a terminating zero;
 *   - during the call no other thread or signal handler frees or writes a
 *     range, or reads one that the function writes;
 *   - two different addresses do not name the same memory;
 *   - the call goes through these declarations, and no cast hides a warning
 *     about the type of a pointer. A cast from a pointer to a character type
 *     to one to uint8_t or int8_t is fine.
 *   - no longjmp, cancellation of a thread or signal handler ends the call
 *     before it returns; the end of the whole program is fine.
 * The behavior of a call that breaks a promise is undefined, unless a check stops
 * the call.
 *
 * No other function of the program, its libraries or its target environment
 * may have the name of one of these. */
/* Some of these call C again. For each, the caller also promises:
 *   - the functions of C that it names do not touch a range of this call,
 *     also through a function that they call, unless the range is passed to
 *     them. For those that it names with values only, the author of the
 *     declaration promises this, and the caller has nothing to read;
 *   - an object of a type of C is alive during the call, and what those
 *     functions can free or write through it does not overlap a range or
 *     another object of this call. */

/* run
 *   nonnull s: span<read,u8>
 *     s_len elements; NULL stops the program
 *   nonnull out: span<write,u8>
 *     out_len elements, written, and initialized before the call; NULL stops the program
 *   can call, with values only, note
 */
uint32_t run(const uint8_t *s, size_t s_len, uint8_t *out, size_t out_len);

/* again
 *   n: u32
 *   can call, with values only, note
 */
uint32_t again(uint32_t n);

#endif
