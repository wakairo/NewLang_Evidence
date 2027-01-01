# 第34回 Track M

- `forms.py NEWLANGC [--run]`：§18.1e の3形（変える・組み直す・作り直す・作る）を、`if`、`match`、`break`、関数の末尾、早期 `return` で並べた正しい例と負例。`--run` は gcc と ASan/UBSan で動かす（確保の失敗を含む）。最後に誤受理の数。
- `one.py NEWLANGC`：元が1人の時（片方の腕だけ、両方の腕）。選ぶ前に写した `ptr` がいつ使えるか。
- `*-5b1a13b0.txt`：開始のmainでの結果。
- `loop.py NEWLANGC`：くり返しの仮引数で持ち主を取り替えて運ぶ形。`ptr` と `HeapArray`。
- `SUMMARY_TABLE.md`：要約の一覧の正本。仕様の差分は PR 2680。
- `rows.py NEWLANGC`：要約の一覧（#2596）の行ごとの最小例。元の関数と、要約に書ける事だけを本体にした関数（知らない値はCの関数、示した事実は `assert`）を、同じ呼ぶ側で比べる。後者で正しい例が通り誤りが断られれば、その語で足りる。
- `two-roots.nl`：根が2つある包みを、`if` の腕から元のまま選ぶ形。main `5b1a13b0` で通り、ASan/UBSanの実行も正しい。
- `judge.py NEWLANGC...`：候補の判定。`forms.py` の例を流し、正しい例の値と、負例を本来の理由で断るかを分けて数える。くり返しの形は `loop.py`。
- `ends.py NEWLANGC...`：持ち主を終わらせる関数の要約（Pの試作）への反例。`ends-dd747130.txt` は最初の試作、`ends-931c395d.txt` は直した試作の結果。
- `deep.py NEWLANGC...`：元が1人の時と、重ねた選択。`judge-7af13199.txt`、`deep-7af13199.txt` は本線の最初の候補の結果。
- `OLD_ROUTE_SPEC.md`：古い専用の道を外す時の、`array_element` と `main` の結果の仕様の文案（第35回用）。
- `loop2.py NEWLANGC`：§34.9 のくり返しの文を1句ずつ当てる例。「測」は下限の外で、通っても断ってもよい。`*-f31cdd06.txt` は本線の2つ目の候補の結果。`loop.py` の「入れ替えた後の前の ptr」は例の書き方の誤り（名前の重複）で断られるので、`loop2.py` の「くり返しの前のptrを後で読む」で見る。
- `ext.py NEWLANGC`：根が外側のDomainに属する包み。合流3形とくり返し。`*-da1e9a7d.txt` は本線の3つ目の候補の結果。
- `extfn.py NEWLANGC`：外側のDomainの包みを関数の仮引数で受け取る形。定義の仮定が呼出しごとに確かめられるか。`extfn-aa4d6516.txt` は本線の4つ目の候補の結果。
