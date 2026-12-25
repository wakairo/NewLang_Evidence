/* Generated from c163.nl. Change that file, not this one.
 * newlangc 0.1.0 (P0 bootstrap), sources sha256:cd890b23cc2bae621e33685e69e72c13b61344258914416d76f04501a44dc4de
 * --emit-c-library --contracts=check */
#ifndef NEWLANG_EXPORT_c163
#define NEWLANG_EXPORT_c163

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

/* byte_class
 *   nonnull isprint: ref<read,Array<bool,256>>
 *     256 elements; NULL stops the program
 *   nonnull isspace: ref<read,Array<bool,256>>
 *     256 elements; NULL stops the program
 *   wide_char: u32
 *   single_byte: bool
 *   nonnull prints: ref<write,bool>
 *     1 element, written, and initialized before the call; NULL stops the program
 *   nonnull in_word: ref<write,bool>
 *     1 element, written, and initialized before the call; NULL stops the program
 *   an overlap of isprint and prints stops the program
 *   an overlap of isprint and in_word stops the program
 *   an overlap of isspace and prints stops the program
 *   an overlap of isspace and in_word stops the program
 *   an overlap of prints and in_word stops the program
 */
bool byte_class(const bool *isprint, const bool *isspace, uint32_t wide_char, bool single_byte, bool *prints, bool *in_word);

#endif
