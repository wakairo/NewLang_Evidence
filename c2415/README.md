# C combined review #2415

Public test sources, GCC build transcript, CHECK diagnostics and emitted C with results. The combined compiler was built from the listed tree with GCC strict C17 O1 without compiler sanitizer. The two public harnesses use UBSan on generated C output. p2410 covers 11 positives and 3 expected rejects. p2412 covers 12 positives and 7 expected rejects. The extra borrowed sum direct/helper comparison was written independently by C using public source only. It does not contain R source or oracle.
