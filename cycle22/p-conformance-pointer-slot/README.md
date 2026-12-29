# 第22回 #2557 · 局所 ptr 保持場所への書込み貸出

基準は Compiler `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79`。私有候補は commit `c222b1a9a62d7f00013fcd9ea4a7540673b68c24`、tree `9ca675006effd5f9bd80b769fea5a3efcd9b8632`。このEvidenceの枝には試料と実測を収めた。候補の製品差分はCと主Pの作業域に渡した。

## 実測

| 対象 | CHECK 成功／拒否 | 通常C17生成 成功／拒否 |
| --- | --- | --- |
| GCC 14.2 Release frontend-only 基準 | 2／15 | 2／15 |
| 同構成の候補 | 9／8 | 9／8 |

候補の9正例はGCC 14.2／Clang 23.1.3 の厳格C17 O0・O2 と両ASan＋UBSanで計54 native成功。通常の実行時契約検査を有効にして、元のtoken、置換が返す旧token、書換え後のtokenが示す先の値を照合した。固定原本、複数の書換え、二つの独立slot、枝の実行が異なる実呼出し、未変更のポインタ読み貸出しを含む。退役した参照先のtokenを格納していたslotの上書きも確認した。

診断は、厳密型 `P3-TYPE-MISMATCH`、scope外への参照持出し `P8-EXIT-DEPENDENCY`、tokenだけでの書込み `P3-WRITE-REF-REQUIRED`、退役済み旧tokenの再貸出し `P3-STALE-POINTER`。異なるptr状態を合流する2形は両入口 `P6-JOIN-PRECISION`。slot refからptr<ptr<T>>を発行する形は `P3-POINTER-SLOT-POINTER-PROFILE`。正負17形すべてでCHECKとC生成の合否が一致し、両版の23拒否走行で既存の名前付き出力を保った。

別に既存登録 `local_root_checked_c.integration` と `node_link_source.integration` が2/2。GCC 14.2 Debugとcurated LLVM 23.1.3の全target・全件はこの固定時点で実行中。この資料の数字はRelease frontend-onlyと生成後Cの測定。

## 採用範囲と根拠

候補で貸せる形は、対応するptr tokenを受け取った、独立した直接字句slotの書込み。既存のexact ref、実型、scope、依存、競合の検査を通す。C17はCHECKが各字句使用時に記録したpackageと、同じslotのincarnation・実際の貸出しを照合する。別worldから継承したprefixの外の値には、そのworldでのslot書込みを求める。ptr_to_ptrと、異なる参照先を一般に合流する精度は今回の範囲外。

## 再実行

`results/` 以下にstdout、stderr、status.tsv、受理時の生成Cを保存。コピーした計測フォルダから既存 `results/` を取り除き、次を実行する。

~~~sh
ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 UBSAN_OPTIONS=halt_on_error=1 \
  python3 exercise.py BASE_NEWLANGC CANDIDATE_NEWLANGC /usr/bin/gcc-14 /path/to/clang-23.1.3
~~~

[適合RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8171065580) · [Cの固定原本と期待値](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8171509598) · [固定仕様 §13.8](https://github.com/wakairo/NewLang_Compiler/blob/fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79/docs/reference/NewLang_v0_spec.md#L3318-L3336) · [固定仕様 §17.4](https://github.com/wakairo/NewLang_Compiler/blob/fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79/docs/reference/NewLang_v0_spec.md#L4019-L4043)
