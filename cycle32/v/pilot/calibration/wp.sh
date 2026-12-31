#!/bin/sh
set -eu
frama-c -wp -wp-rte -wp-prover qed -wp-fct last /calibration/bounds.c > /tmp/wp-ok
cat /tmp/wp-ok
grep -Eq 'Proved goals:[[:space:]]+([0-9]+)[[:space:]]*/[[:space:]]+\1$' /tmp/wp-ok
frama-c -wp -wp-rte -wp-prover qed -wp-fct wrong /calibration/bounds.c > /tmp/wp-bad
cat /tmp/wp-bad
if grep -Eq 'Proved goals:[[:space:]]+([0-9]+)[[:space:]]*/[[:space:]]+\1$' /tmp/wp-bad; then exit 1; fi
