# break one guard of the copy at a time; which bad examples get through?
rm -rf /tmp/pwm; mkdir /tmp/pwm; cp -a /tmp/pw/. /tmp/pwm/; rm -f /tmp/pwm/.git
[ -d /tmp/fbm ] || CC=gcc-14 cmake -S /tmp/pwm -B /tmp/fbm -G Ninja -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Debug -DCMAKE_C_FLAGS="-Wno-error" >/dev/null
F=/tmp/pwm/src/semantic_check.c
m(){ cp /tmp/pw/src/semantic_check.c $F; python3 - "$2" "$3" <<'P'
import sys
p='/tmp/pwm/src/semantic_check.c'; s=open(p).read(); a,b=sys.argv[1:3]; assert s.count(a)>=1,a; open(p,'w').write(s.replace(a,b,1))
P
 ninja -C /tmp/fbm newlangc 2>&1 | grep ' error'; echo "== $1"; python3 ${CASES:-/tmp/c2480/loan.py} /tmp/fbm/newlangc /tmp/pk/m | grep -E 'BAD|^bad'; }
m "end keeps the epoch" "            end_domain_epoch(c, old.governing_domain);" "            if (0) end_domain_epoch(c, old.governing_domain);"
m "heap not scanned" "            !package_closed(c, p.current_value, domain, 0))" "            !package_closed(c, p.current_value, domain, 0) && 0)"
m "join ignores the Domain" "        if (!one || (domain && one != domain) || !domain_closed(world, one))" "        if (!one)"
