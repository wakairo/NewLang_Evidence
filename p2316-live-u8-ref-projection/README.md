# #2316 live u8 ref historical projection | P evidence

This test-only follow-up to Draft #2318 promotes two historical unsupported
expectations to checked live-scoped-ref positive cases. The archived historical
scripts are byte-identical to their original frozen SHA-256. `raw/old-two-ctest.log`
is the original local RED at repaired compiler HEAD `98d85428927fbf800b2db94ed5b74a3486598e27`.
`raw/repaired-two-ctest.log` and `raw/targeted-ctest.log` are the final local
normal results at `e213bee4f8fe283fcd405e7c3e91f28a32536b6d`. The latter
includes generated-code native observation under strict GCC C17 O0/O2 and
positive, rejection, pointer lifetime, rollback and named-output checks.
The two `*-clang.log` files hold strict Clang C17 O0/O2 observations.

`raw/public-pin.json` identifies base, parent, HEAD, tree, synthetic merge,
combined diff, test-only diff, local checks and naturally started CI runs.
`raw/test-only.patch` is the single follow-up patch. Earlier FIRST, production
and pointer lifetime repair evidence remain at Evidence commits `830d33a` and
`74c34fe`; this archive does not replace them. Hosted Required CI is distinct
and was in progress at archive creation. No independent R source is included.

Run `python3 -B verify-evidence.py check .` to check every archived byte.
