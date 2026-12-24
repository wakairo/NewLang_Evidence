#!/bin/bash
# Ubuntu 24.04 で、参加者の環境を作る。  setup.sh NewLang_CompilerのCOMMIT 置き場所
set -euo pipefail
commit=${1:?COMMIT} dest=${2:?置き場所}
sudo apt-get install -y gcc-14 g++-14 cmake python3 git
git clone https://github.com/wakairo/NewLang_Compiler.git "$dest/compiler"
git -C "$dest/compiler" checkout --detach "$commit"
cmake -S "$dest/compiler" -B "$dest/build" -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc-14
cmake --build "$dest/build" --target newlangc -j2
echo "export NEWLANGC=$dest/build/newlangc"
