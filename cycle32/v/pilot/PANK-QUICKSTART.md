The version is Pank Minus 0.7. Use read @language for the compiler's fixed
reference (byte slices). This task uses scalar C ABI calls. Use
`unchecked extern(c) fn pilot_get(index: u64) -> u64;` and declare all
void C functions as `-> unit`. Export `export(c) fn pilot_main() -> unit`.
The host's ABI contracts count as external assumptions only for the stated
boundary. Keep all owner state in Pank. Consider `try_heap_array<T>(n)`,
`match` on allocation, short scoped loans, explicit `release_heap`, separate
plain scalar metadata, and completed direct owning fields. Validate an index
against the actual span length before `element`. Keep diagnostic probes and
proof claims about constraints apart. `newlangc --check candidate.nl` is the
normal static gate; `newlangc --contracts=check --emit-c-library candidate
candidate.nl --c-header /abi/pilot_abi.h` produces strict-C build input. The source must use the designated
implementation language throughout.
