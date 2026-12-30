#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
root=$(mktemp -d)
chmod 755 "$root"
label="pank-cycle28-summary-lab:run-${root##*.}"
cleanup() {
    docker image rm "$label" >/dev/null 2>&1 || true
    rm -rf -- "$root"
}
trap cleanup EXIT
python_bin=$(readlink -f "${PYTHON_BIN:-/usr/bin/python3}")
stdlib=$("$python_bin" -c 'import sysconfig; print(sysconfig.get_path("stdlib"))')
mkdir -p "$root/usr/bin" "$root/usr/lib" "$root/lab"
cp "$python_bin" "$root/usr/bin/python3"
cp -a "$stdlib" "$root/usr/lib/"
ldd "$python_bin" | awk '/=> \/.* \(/ {print $3} /^[[:space:]]*\// {print $1}' >"$root/lib-inventory"
while IFS= read -r library; do
    mkdir -p "$root$(dirname "$library")"
    cp -L "$library" "$root$library"
done <"$root/lib-inventory"
rm "$root/lib-inventory"
cp check-frame.py queries.json results/C-record.json "$root/lab/"
chmod -R a+rX "$root"
tar -C "$root" -cf - . | docker import - "$label" >/dev/null
docker run --rm --network none --read-only --cap-drop ALL --security-opt=no-new-privileges \
    -e PYTHONHOME=/usr -w /lab "$label" /usr/bin/python3 -I -c '
import pathlib
import runpy
import sys
body = pathlib.Path("/workspace/scratch/cycle28-c/summary/inputs/C_disjoint.nl")
assert not pathlib.Path("/workspace").exists() and not body.exists()
print("workspace_visible\tno", flush=True)
print("lab_files\t" + ",".join(sorted(p.name for p in pathlib.Path.cwd().iterdir())), flush=True)
sys.argv = ["check-frame.py", "C-record.json", "queries.json"]
runpy.run_path("check-frame.py", run_name="__main__")
'
