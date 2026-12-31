#!/bin/sh
set -eu
why3 config detect
if why3 prove -P 'Z3,4.8.12,noBV' /calibration/ownership.mlw > /tmp/why3 2>&1; then
    cat /tmp/why3
else
    cat /tmp/why3
    exit 1
fi
grep -q 'Valid' /tmp/why3
why3 prove -P 'Z3,4.8.12,noBV' /calibration/ownership-invalid.mlw > /tmp/why3-incomplete 2>&1 || :
cat /tmp/why3-incomplete
grep -Eq 'Unknown|Invalid' /tmp/why3-incomplete
