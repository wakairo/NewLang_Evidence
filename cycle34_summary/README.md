# 第34回の要約（Track P、#2596）

main `5b1a13b0` に対する物（`unknown-summaries.patch` は PR 2681 でmain `c62b9eaf` に入った。`lengths-candidate.patch` は `c62b9eaf` にそのまま当たる。第35回へ送り）。**独立Rは読まないでください。**

- `unknown-summaries.patch`：使えない要約を「不明」と出し、持ち主の素通しから仮の変種を消す直し（2コミット）。`git am` で当てる。
- `only-summaries.patch`：本体への復帰を禁じた試験用の版。上の2コミットの後に当て、`-DNEWLANG_SUMMARY_RETURN=never -DNEWLANG_SUMMARY_ENTRIES=always` で組み立てる。普段の構成には入れない。要約の無い関数を呼ぶと `SUMMARY-NONE` で断り、入口かCの生成が要約で足りない時は終了コード6。古い専用のくり返しの道は使わない。
- `compare.py 一覧 出力 新 旧`：合否、診断、生成Cを比べる。`run_both.py 新 旧 一覧`：生成したCを両方動かし、終了コード、出力、確保と解放の数を比べる（確保を1回目、2回目、3回目に失敗させた物も）。`track.h` は数える確保。同じフォルダから `/tmp/track.h` へ写して使う。
- `definitions.py 版 一覧`：定義ごとに、何で決まったかと、本体を開いた理由を数える。
- `rescued.txt`：リポジトリの .nl のうち、本体への復帰で通っている98本。1列目の6は、検査は通り、一般の道のC生成が書けない物（古い専用の道）。

## 試作（本番には入れていない）

- `lengths-and-owners.patch`：`unknown-summaries.patch` の後に当てる。語を3つ足す。
  1. 結果の数と、引数のspanの長さの大小（`below_length`、`at_most_length`）。`Option` や `struct` の中の数も。
  2. 受け取った持ち主を全部終わらせる関数（`ends`）と、そのまま返すだけの関数（`hands`）。要約の本体は、持ち主の終わらせ方をPankで書いた物。前提はその本体の検査が確かめる。
     **linkを持つ型の持ち主は外した**（Mの反例、#2596 issuecomment-8282108007）。終わらせる前にlinkの先を読む関数の前提は、型から決まらない。`hands` は、関数の中で何も呼ばない時だけ。
  3. `byte` を普通の値として扱う。
- **`lengths-candidate.patch`：本番の形（試験 `tests/p2596/lengths.py` つき、`git am` で `unknown-summaries.patch` の後に当てる）。** `lengths.patch` と同じ中身で、要約の本体を書く場所を8 KBへ減らし、入らない時は本体を開くようにした。
- **`lengths.patch`：上の1と3だけの版。審査してもらうのはこちら。** 2（持ち主）は、MとFが誤受理を合わせて4種類見つけたので取り下げた。`lengths-and-owners.patch` は記録として残す。Mの1種類だけを塞いだ版で、**Fの3種類の誤受理はまだ通る。**
- `only-summaries.patch` は、この試作の後に当てる版。仕事の上限も普段と同じにした。
- `owners_ended.py`：持ち主の組合せの正例7と負例13。`/tmp/s42`（試作の前）、`/tmp/p2`（試作の前の版。今の試作も同じ結果）、`/tmp/only4`（復帰を禁じた試作）を比べる。
- `rescued-after.txt`：試作の後も、本体への復帰で通っている87本（検査70本、C生成17本）。Mの反例で範囲を狭めた後の数。

## 古い専用の道（`old-route/`）

- `coordinates.patch`：`uintptr` の計算と、`Array<Option<u8>,4>` の構築を、一般の道でCにする試作（`unknown-summaries.patch` の後）。
- `gen.py 版`：古い専用の道だけがCにできる76本（一覧は `/tmp/gen`。リポジトリの分は `rescued.txt` の1列目が6の行）の結果を数える。
- `element-profile.nl` と `element-ordinary.nl`：同じ意味の2つの書き方。前の方は、古い専用の道でしかCにならない。

## linkの先の前提を、要約が言う（監査だけの試作、`link-premises/`）

**受理にも生成Cにも使わない。** `--audit-summaries` の時だけ働く。

- `premises.patch`：`unknown-summaries.patch`（main `c62b9eaf` に入った）と `lengths-candidate.patch` の後に当てる。監査の出力に、関数ごとの `assumed`（定義の検査が当たり前とした事）と、呼出しごとの `premises_held`、`premises_open`、`premises_not_held` を足す。
- `check.py 版 [-v]`：`programs.json` の64本（Mの `ends.py` 18、Fの `prem.py` 36、別名と合流と上書き10）で、本体が断った呼出しに、破れた前提があるかを見る。1つも名指しできない物があれば失敗する。
- `never.py 版 一覧 間隔`、`sweep.py 版 一覧 間隔`：広い集合で同じ事を数える。
- 名前を付けるのは入口の値だけ：引数、その欄、変種の中身、`ptr` の先。値の写しは印を運び、書き換えた場所と、合流で違う物になった値からは印が消える。印が無い物は「名前が無い」と出る（本体を開くべき物）。

## 締めの表（#2596 issuecomment-8283195739）

- `programs.py 一覧 出力`：プログラムごとに、普段の版と本体なしの版の終了コード（中の `/tmp/len3`、`/tmp/only7` を自分の版に変える）。0は要約のみ、3は本体で救済、6は古い道。
- `reasons.py`：救済された物の、最初の理由。`not-by-summaries.txt`：リポジトリの89本（救済66、古い道23）。
