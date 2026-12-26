#ifndef S48_H
#define S48_H
#include <stdint.h>
/* 試し：欄の型は sqlite の wal.c のまま。呼び先は代役 */
typedef struct Wal { void *db; int16_t readLock; uint8_t writeLock; int calls, fail, blocking; } Wal;
static inline int wal_enable_blocking(Wal *w) { return w->blocking; }
static inline void wal_disable_blocking(Wal *w) { w->calls += 100; }
static inline int walLockExclusive(Wal *w, int i, int n) { (void)i; (void)n; w->calls++; return w->fail ? 5 : 0; }
static inline void walUnlockExclusive(Wal *w, int i, int n) { (void)i; (void)n; w->calls += 10; }
#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>
_Static_assert(_Generic((((Wal *)0)->readLock), int16_t: 1, default: 0), "Wal.readLock is not i16");
static inline int16_t wal_read_lock(const Wal *s) { return s->readLock; }
_Static_assert(_Generic((((Wal *)0)->writeLock), uint8_t: 1, default: 0), "Wal.writeLock is not u8");
static inline uint8_t wal_write_lock(const Wal *s) { return s->writeLock; }
static inline void wal_set_write_lock(Wal *s, uint8_t v) { s->writeLock = v; }
#endif
