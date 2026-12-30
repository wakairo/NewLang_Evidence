#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
root=$(mktemp -d)
label="pank-cycle29-summary-lab:run-${root##*.}"
cleanup() {
    docker image rm "$label" >/dev/null 2>&1 || true
    rm -rf -- "$root"
}
trap cleanup EXIT
py=/usr/bin/python3
stdlib=$("$py" -c 'import sysconfig; print(sysconfig.get_path("stdlib"))')
mkdir -p "$root/usr/bin" "$root/usr/lib" "$root/lab"
cp -L "$py" "$root/usr/bin/python3"
cp -a "$stdlib" "$root/usr/lib/"
while IFS= read -r library; do
    mkdir -p "$root$(dirname "$library")"
    cp -L "$library" "$root$library"
done < <(ldd "$py" | awk '/=> \/.* \(/ {print $3} /^[[:space:]]*\// {print $1}')
cp subset-summary.py results/grow.json inputs/sum.client inputs/BAD_sum.client "$root/lab/"
chmod -R a+rX "$root"
tar -C "$root" -cf - . | docker import - "$label" >/dev/null
pin=$(sha256sum results/grow.json | cut -d ' ' -f1)
docker run --rm --network none --read-only --cap-drop ALL --security-opt=no-new-privileges \
    -e PYTHONHOME=/usr -w /lab "$label" /usr/bin/python3 -I -c '
from pathlib import Path
import subprocess
import sys
assert not Path("/workspace").exists() and not Path("producer.nl").exists()
print("package", ",".join(sorted(p.name for p in Path.cwd().iterdir())), sep="\t")
for source, wanted in (("sum.client", 0), ("BAD_sum.client", 2)):
    check = subprocess.run([sys.executable, "-I", "subset-summary.py", "check",
                            "grow.json", sys.argv[1], source], capture_output=True, text=True)
    assert check.returncode == wanted
    print(source, wanted, (check.stdout or check.stderr).strip(), sep="\t")
' "$pin"
