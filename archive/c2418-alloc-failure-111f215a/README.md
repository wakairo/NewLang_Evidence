# Allocation failure paths for PR #2418 at 111f215a

Track: Coordination. The three `.c` files are candidate output for programs that Compiler main
7b43313 could not emit. Sources: `loan-open-alloc-both-arms.nl` in `c2394-baseline-20261222`,
`ok-heap*.nl` in `c2418-review-111f215a`. A = allocated, F = failed, D = released, by attempt.
rc 134 for masks 1 and 3 is the program's own assertion, which expects the first allocation to
succeed; no release is due on that path.
