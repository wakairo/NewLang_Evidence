/* Generated from growing-buffer.nl. Change that file, not this one.
 * newlangc 0.1.0 (P0 bootstrap), sources sha256:c1363efc3661bcae07b01f828e5858430fe5afd70a9d219b9a8ce7871fa788a3
 * --emit-c-library --contracts=check */
#ifndef NEWLANG_EXPORT_growing_buffer
#define NEWLANG_EXPORT_growing_buffer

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

/* append_three
 */
uint8_t append_three(void);

#endif
