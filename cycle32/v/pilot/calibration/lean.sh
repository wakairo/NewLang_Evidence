#!/bin/sh
set -eu
lean --version
lean /calibration/Scope.lean
printf 'theorem bad : (2 : Nat) = 3 := rfl\n' > /tmp/Bad.lean
if lean /tmp/Bad.lean >/tmp/failure 2>&1; then exit 1; fi
cat /tmp/failure
