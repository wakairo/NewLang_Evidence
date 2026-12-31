Use C17 and the common logical ABI in TASK.md. Within the pinned image you can
run GCC 14, CBMC, Frama-C WP/RTE/Eva, Z3, Why3 and Lean. GCC -fanalyzer,
ASan and UBSan supply diagnostics with different scopes. WP can help verify
numeric and memory contracts. For external allocation/free responsibility
use an explicitly connected occurrence and ownership model. Do not claim an
unimplemented ACSL feature or an unresolved or bounded result as a full proof.

Why3 can be called as `why3 prove -P Z3,4.8.12,noBV obligation.mlw` for
integer obligations. Choose the full bit-vector-capable variant for bit-vector claims.
