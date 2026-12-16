# P2290 scalar consumer admission

The FIRST directory preserves the editing-before sources, expectations and raw
baseline checks. The initial-stop directory records the original P1933
CHECK/C17 mismatch, including stdout and both named output paths.

Logs ending in `classification.tsv` contain the base and original trial CHECK
and stdout-C17 statuses, in that order. The final classification adds separate
base, preview and final-candidate status pairs. The selected-contract-final
directory is the corresponding raw record. P1933-side-by-side records the
existing and absent named outputs for selection, Copy and unrelated actuals,
with and without the widening.

The private compiler checkpoints are recorded by identity. This archive
contains owned test and observation evidence. The compiler change itself is
published through the independently qualified Compiler Draft PR.
