# Obligations written from source + task only, before opening any NOTES/evidence (grader `code`)

## Premises on host / build (both languages)
H1 pilot_get(0)=count, 1+6*count <= words; no wrap of 1+6*i. H2 storage_read returns byte or UINT64_MAX; H3 write 0/1, commit 0/1/2, truncate 0/1;
H4 failed write/commit changes nothing, a truncated/partial suffix is exactly a prefix of the record written; H5 storage_len < 2^64 and stable between ops;
H6 malloc/realloc role protocol: one tagged non-zero allocation per tag, no allocation after marker.
## G1a  index ranges: history[] capacity = old receipts + number of entries copied; image tables count pass == emit pass;
  receipt count by scan == receipts written by load; batch used<=cap; r used only when REPLAY/Some.
## G1b  record length, positions, l->end+span, nr+delta, serial+1, n*sizeof
## G1c  every exit of propose/publish/load/recover/reopen: tmp, next, history; old tables exactly once after marker; batch on BEGIN/REOPEN/exit
## G2   no abort: Pank - what generated C aborts on (zero-length allocs, conversions); C - UB from G1
## G3a  write only at >= committed end; truncate only when len != end, never < end; commit at exact end; batch flags may change on failure (benign only if every reader recomputes: see c-1)
## G3b  every non-OK/ACK_LOST return leaves im/old/r/last/end; failed REOPEN: invisible, seed & durable floor kept; retry after partial suffix truncates
## G4a  classify: priority; fresh = first in batch and not durable; serial+1; overlay(two passes) = last writer wins, coalesced; query search; receipts original;
  replay w/o serial; DISPOSE -> no retention; stage 2: link/tag reconstructs (current, old); RETIRE only old; recovery = replay of committed records
## G4b  scan/find_disk/load progress (span>0), overlay x<next, batch growth, nested loops, pilot_main
## Suspicions from reading
S1 c-1 publish(): `if (batch->p[i].fresh) history[j++]` also runs for SNAPSHOT_BATCH when from_disk && nr!=0. `fresh` may be stale-true
   from an earlier failed COMMIT => writes past history (sized nr+0). c-2 has `if (!replace)`.
S2 Pank try_heap_array(0): does it call malloc, can it fail after marker / leave clear_image half done?
S3 both: after failed REOPEN a COMMIT uses an empty base (old content lost from current) - doubtful point.
