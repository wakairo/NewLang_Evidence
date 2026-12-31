#!/bin/sh
set -eu
why3 config detect
for solver in Z3; do
  why3 prove -P "$solver" /calibration/ownership.mlw > /tmp/why3
  cat /tmp/why3
  grep -q 'Valid' /tmp/why3
done
