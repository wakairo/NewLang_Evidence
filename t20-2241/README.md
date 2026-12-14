# Trial 20 first specification bundle

This archive contains four original C validation stdout and exit-status records.

Protected base: fcba47ca84b49720d35caf2633a75eac6cad664d.
Initial candidate: aed39f728ddfe63f926b65d6830cfaa6140081bc.
Final candidate: b4c30fe0b5ef8917b66b09c1f8deb09b82622759.
Final tree: 136b80972054b0daed80c029bc872bff40464d11.

The initial run verified the artifact snapshot hashes and stopped at the
coordinator's temporary wording/table assertion. No compiler test ran.
The final run verified the snapshot hashes, the seven policy dispositions
and the specification/evidence boundary, then passed 11 existing focused tests.

The [C review](https://github.com/wakairo/NewLang_Compiler/pull/2241#issuecomment-7688444043)
records the source-only independent F conclusion and the separate independent R
observation on protected base. The R inputs and raw files are outside this cohort.
Required GitHub CI results are tracked on
[PR #2241](https://github.com/wakairo/NewLang_Compiler/pull/2241).
