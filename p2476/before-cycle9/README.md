# 9回目の前の調査（Compiler #2476）

基点は Compiler main `32df9c8`（`src/` は `35c23a2` と同じ）。どれも写しで試したもので、製品の変更ではない。GCC 14、Clang 23、Debug。

- `owner-exit-probe.patch`: p2199 の11件（6件＋5件）を普通の経路で通す試作。`run6.sh` は旧生成物との確保・解放順の比較、`neg.py` は責任を1つ壊した64例と正しい8例、`pos.py` は新しく通る形。`supp`＝この試作に `../tools/suppress.patch` を重ねたもの。
- `fault.py`: 環境変数 `NLF` で故障を1つ選べる版を作る（適用先は `/home/user/m9s`）。`fr.sh` は #2482 の前（`3d7d898`）と今の 3つのnative試験へ同じ故障を入れる。結果は `faults-three-tests.txt`。関係する262試験の結果は `faults-262-tests.txt`。
- `region-check-probe.patch`: 解放のregionを生成時に照合する最小の検査の試作。`swap.nl` は2つの確保の Allocation と Storage を入れ替えた例。
- `payload.nl`、`root_write.nl`: 終了コードの違いの2件。`exit3.nl`: 今のmainで `--check` は0、生成は3になる例。
