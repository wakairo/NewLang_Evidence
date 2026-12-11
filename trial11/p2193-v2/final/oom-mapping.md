# P6 Trial 11 OOM recovery trace

Both executables ran the P-owned input `custody-live-relay-original.nl`. Its SHA-256 is `fa3446a6fdce13656db61e38a7dbd661a1e97163a6aa16672692e92d4b62ab2e`. The reference is compiler HEAD `ea8fb892fa32e081fdb44e9815cb2a3fb4e3c0fc` and the repaired HEAD is `1bba13316f4c11b3a5ca52b007748eec380fe4af`. The trace used GCC `-O3 -DNDEBUG -g` with glibc 2.41. Ordinals are one-based within the actual compiler entry. The allocator trace captures a fresh process for each injected attempt and records the receipt separately from compiler stdout and stderr.

| C-published ordinal | P ordinal on both heads | Compiler side file and line | Why full success is possible |
| --- | --- | --- | --- |
| CHECK 2, stdout 3, named 7 | CHECK 2, stdout 3, named 7 | `src/source.c:87` | The `fread` call reaches glibc's `_IO_file_doallocate`. Its optional stream buffer falls back to unbuffered input. The compiler still verifies the entire byte sequence and I/O completion. |
| CHECK 426, stdout 427, named 431 | CHECK 427, stdout 428, named 432 | `src/semantic_check.c:15193` in v1 and `:15226` in v2 | glibc `qsort_r` allocates temporary sort storage and falls back to in-place heapsort on failure. The compiler's comparator orders function names deterministically. Registration and issuance run afterward through their ordinary checks. |
| stdout 7830, named 7834 | stdout 7813, named 7817 | `src/main.c:6664` | The staged `fwrite` reaches the optional libc stream buffer only after the authenticated C17 emitter finalized its byte buffer. Direct stream writes recover while the complete-length, flush and target publication checks still apply. |
| stdout 7831 | stdout 7814 | `src/main.c:6896` | The staged, complete output is copied to stdout. glibc can write without its optional buffer, and the final `fflush` and error guard still run. |

The P replay compared full stdout, stderr and named output with the same executable's un-injected result. The CHECK, stdout and named recovery counts were 2, 4 and 3 respectively. C supplied the reported ordinals in its public ruling. The stack, output hashes and counts in this archive are P measurements from P's own input. [C ruling](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7617174393)
