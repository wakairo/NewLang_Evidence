f=$1; for b in $A $B; do o=$($b "$f" 2>&1; echo "rc$?"); echo "$o" | sha256sum | cut -c1-12; echo "$o"|tail -1; done | paste -sd' ' | sed "s|$| $f|"
