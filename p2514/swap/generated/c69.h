/* Generated from c69.nl. Change that file, not this one.
 * newlangc 0.1.0 (P0 bootstrap), sources sha256:cd890b23cc2bae621e33685e69e72c13b61344258914416d76f04501a44dc4de
 * --emit-c-library --contracts=check */
#ifndef NEWLANG_EXPORT_c69
#define NEWLANG_EXPORT_c69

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
 * The behavior of a call that breaks a promise is undefined.
 *
 * No other function of the program, its libraries or its target environment
 * may have the name of one of these. */

/* match_fstype_core
 *   cstr ty: Option<span<read,u8>>
 *     the text before the first zero; NULL is None
 *   cstr pattern: Option<span<read,u8>>
 *     the text before the first zero; NULL is None
 */
bool match_fstype_core(const char *ty, const char *pattern);

#endif
