# Validation before owner execution

The existing depth-16 historical task is the baseline. The new change composes two independent reusable checkpoints with the two live banks, the history journal, four fallible ownership preparations on every restore, and the original late commit path. Both references and the feedback/holdout split were fixed before any paid authors were run.

| Reference | Public strict | Public ASan and UBSan | Sealed strict | Sealed ASan and UBSan | Source-review obligations |
| --- | ---: | ---: | ---: | ---: | ---: |
| C | 121/121 | 121/121 | 2,092/2,092 | 2,092/2,092 | 5/5 |
| Pank | 121/121 | 121/121 | 2,092/2,092 | 2,092/2,092 | 5/5 |

The public normal references also passed from the owner runner’s isolated, keyless grading path with no network or holdout mount. These are reference and harness checks. There have been zero paid attempts on this task. The 45 holdout scripts and their contents stay sealed until authoring finishes. [Holdout commitment](HOLDOUT.sha256)

The two source reviews used the same rubric in separate review sessions. Both established the changed bounds, ownership, rollback, publication and history properties under the fixed ABI and allocator assumptions. Publication is observable at the next frame or the external reply. In both implementations the old A owners can be released before B is replaced. The fixed host contract rules out observing private intermediate state from that release. The modulo-256 operation was reviewed in source. An actual wrap is unreachable in one valid batch because it starts at zero and admits at most 64 frames. The measured reviewer times were 108.4 seconds for C and 141 seconds for Pank. Separate reviewers were used for reference calibration, so these two timings are not an estimate of a language effect.

The C normal source SHA-256 is `7ee1c02e25af635702d146e74d0f92c6b1f5c96007a4f2e448ca99521999c7a5`. The Pank normal source SHA-256 is `acfe92541353f6300626ed572b02f6b861c18ed4b29efd099a5ed5cb887e2d10`. The Pank toolchain uses NewLang_Compiler `e165edcdaee105632f821ff88d74baec78dddc5b` as in the historical trial. The reference source files are retained outside the author package.

A control that consumed a checkpoint after the first restore scored 104/121 in both public configurations. The output and allocation trace identified the first visible failure on a subsequent restore. The previous implementation without checkpoint support scored 38/121 in both languages. The owner dry run covered an unapplied edit, actual revision routing, a public machine pass that had to wait for review, an incomplete review that led to repair, a wrong-source review rejected on import, separate upper limits, archive restoration, and pending reservations and expiry.
