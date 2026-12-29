# 第22回、局所ptr保持slotのC対照

候補 `c222b1a9a62d7f00013fcd9ea4a7540673b68c24`、tree `9ca675006effd5f9bd80b769fea5a3efcd9b8632`。Pの固定 GCC 14.2 Release frontend-only バイナリをSHA-256照合後にCの別ディレクトリで実行した。バイナリのSHA-256は `6f5377533c2206d72e7d6066a5b0538637e5ee069c6e43aadeaf1ffab15442b0`。

| 形 | 両入口の観測 |
| --- | --- |
| 書込み貸出内で置換前の直接ptrから読む | 成功、実値11 |
| 同じ貸出内でslotにstoreした後、現在のptrから読む | 成功、実値22 |
| 二つの置換を行い、元の値、途中、旧値、他slotを読む | 成功、全assert一致 |
| 置換しない既存の読取り | 成功、全assert一致 |
| 書換えた場合としなかった場合の異なるptrを合流 | `P6-JOIN-PRECISION`、生成先の sentinel を保全 |
| ptr保持slotへ異なるスカラーをstore | `P3-TYPE-MISMATCH`、生成先の sentinel を保全 |

成功4形は GCC 14.2 と Clang 23.1.3 の strict C17、O0/O2 の計16実行が一致。普通の write 貸出は§13.8の非排他的な capability を使う。貸したslot上の実値とptrが指す対象は区別する。このデータは局所単位の照合で、統合版のF審査と全件CIは別に実施する。

~~~sh
newlangc --check inputs/two-replacements.nl
newlangc --emit-c17-to two-replacements.c inputs/two-replacements.nl
gcc-14 -std=c17 -pedantic-errors -O2 two-replacements.c -o two-replacements
./two-replacements
~~~

[Pの固定候補と対照](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8172341356) · [基線の固定適合対照](https://github.com/wakairo/NewLang_Evidence/tree/4ea9436dcdbcc645793f8a6137719805403d2dec/cycle22/c-conformance)
