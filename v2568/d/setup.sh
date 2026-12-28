#!/bin/bash
# 試験Dの用意と確認（鍵なし、0円、外のAIへは何も送らない）：bash setup.sh ~/cards-d.zip
# 要求の版を確かめて開き、固定したコンパイラで箱を作り、偽のAIで最後まで通し、要求の試験を確かめる。中身は画面に出さない
set -euo pipefail
zip=$(realpath "${1:?cards-d.zip の場所を書いてください}")
cd "$(dirname "$(realpath "$0")")"
fail() { echo "だめ：$1 流さずに、この画面を見せてください。"; exit 1; }
echo "717b0cb1da8d00de3f3fbd9c5afc169910cc853fe127ad595ef04546b5013ae4  $zip" | sha256sum -c --quiet || fail "固定した版と違う cards-d.zip です。"
[ "$(awk '/MemTotal/{print $2}' /proc/meminfo)" -ge 3500000 ] || fail "メモリが足りません（3.5GB以上が要ります）。"
to=~/pank-cards-d
rm -rf "$to"; mkdir "$to"; python3 -m zipfile -e "$zip" "$to"
(cd "$to" && sha256sum -c --quiet SHA256SUMS) || fail "要求のファイルが壊れています。"
echo "よし　要求の版"
rm -rf compiler src; mkdir compiler; git init -q src
git -C src fetch -q --depth 1 https://github.com/wakairo/NewLang_Compiler.git "$(cat COMPILER)"
git -C src archive FETCH_HEAD | tar -x -C compiler; rm -rf src
cmp -s compiler/docs/reference/NewLang_v0_spec.md SPEC.md || fail "仕様書が、コンパイラの版と合いません。"
base=ubuntu:24.04; docker image inspect pank-b > /dev/null 2>&1 && base=pank-b
docker build -q --build-arg BASE="$base" -t pank-d . > /dev/null || fail "箱を作れません。"
echo "よし　箱（コンパイラ $(cut -c1-8 COMPILER)）"
python3 test_run.py | grep -E '^(よし|だめ|全部)' || fail "道具の試験が通りません。"
for q in $(cat "$to/draw.txt"); do
  docker run --rm --network none -v "$to":/bench/cards:ro pank-d python3 /bench/check_card.py "$q" > /tmp/pank-d-$q.log 2>&1 && echo "よし　要求 $q" || fail "要求 $q の試験が通りません。"
done
echo; echo "用意は全部よし。次は、鍵を入れて python3 run.py d です。"
