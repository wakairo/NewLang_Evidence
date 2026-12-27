# 約束を守る別の実装に替えた時に、呼ぶ側で何を省けるか（#2567、第19回、Track B）

main `73012644` の `--check` だけを使う。コンパイラは変えていない。Cは作らず、実行もしない。

- `pairs.py <newlangc> <出力先>`：呼ぶ側1つに、署名が同じ実装を2つ（A、B）付け、Bでも呼ぶ側が通るかを見る。`pairs/` は手で書いた3組。`h1` は渡した書く範囲、`prov` はポインタの出どころ、`va` は直和と引数の関係（これだけは、Aも断られる）。
- `havoc.py <newlangc> <作業場所> <結果.json> 例.nl…`：関数を1つずつ「署名しか守らない実装」に替える。返す値、`ref<write>` と `span<write>` の先は、`unchecked extern(c)` の関数が返す分からない値にする。
  - `all` は、`ref<write>` の先のヒープ配列も別の配列に替える。`keep` は、ヒープ配列を替えない。`result` は元の関数を呼んで結果だけ、`writes` は書く先だけを、分からない値にする。
- `alone.py <newlangc> <作業場所> <結果.json> <all|keep> 例.nl…`：逆に、1つの関数だけ本体を残し、ほかを全部「署名しか守らない実装」にする。通れば、その関数はほかの関数の本体を見なくても検査できる。
- `need.py`：`alone.py` で断られた関数について、どの呼ぶ先の本体を戻せば通るかを探す。

題材は、Track T の公開の10本（`track-t-memo` の `archive/cycle18-plain/` の calendar、groups、intervals、maze、matrix、同 `again/` の hashes、json、sheet、`archive/cycle17-scale/` の web、book。計3,436行）と、第18回の独立R の原本40本のうち main が通す25本（`archive/cycle18-r-originals` の `good/`。2,358行）。

`results/`：`pairs.txt` は小さい組。`s*.json` は `havoc.py`（s1、s2、s3、s4、s5、s7 がTの分。s2 は json の分だけ、hashes は s7 を使う。sr がRの分）。`a-`、`ab-`、`ar-` は `alone.py`（9本、book、Rの分）。

限界：`extern(c, …) type` で名前だけある型と `OneBacking` を書く、又は受け取る6個の関数は替えられず、本体を残した。`main` と `export(c)` の関数は、呼ぶ側としてだけ見た。
