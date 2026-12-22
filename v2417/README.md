# V #2417 — 実OSSのC関数で、解析成功時の保証を比べる

[NewLang_Compiler #2417](https://github.com/wakairo/NewLang_Compiler/issues/2417) の原証拠。
契約と予測は [CONTRACT.md](CONTRACT.md)。`upstream/` は musl の無変更のファイルで、ライセンスは `upstream/MUSL-COPYRIGHT`（MIT）。
`c/t2_original_half.c` は `insque.c` を変更した版で、同じライセンスに従う。
