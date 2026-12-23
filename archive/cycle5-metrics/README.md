# Cycle 5 metrics, measured on 9cb2f3a (same tree as main edda6c4)

- if-to-match-*, moved-into-loan-*: p2437/tools/difftest.py (branch claude/project-thread-lhln6m) with the same compiler on both
  sides and the tests of main 6eb4553 as input for both versions. 482 of 853 comparable programs stop after IF is rewritten to
  MATCH before the change, 483 of 854 after. The added one is p2338/array-other-length-ambiguous.nl: its original form is newly
  accepted. Moving a choice into a loan: 11 stop before and after.
- The musl sources of #2417 (branch claude/project-thread-ydx55l, v2417/) give the same first diagnostic on both versions in
  every file. The contract version of insque and remque stops at AVS-DECL-PROFILE.
- loop-shapes-*.py: shapes that allocate in a loop. Every one that is valid in this profile is accepted. They do not reproduce the
  P14-LOOP-STATE stop that Track R reports for p5a, t3 and t6 of #2448.
