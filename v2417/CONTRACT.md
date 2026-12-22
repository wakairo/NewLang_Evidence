# V #2417 — 対象の選定、契約、予測

固定時点: Pank・C のどちらの対象ソースも、まだ検査もコンパイルもしていない。
コンパイラ: NewLang_Compiler main `7b43313a926706ce50f52ac7cdbc8d28785eebeb`。

## 母集団

| 取得元 | 固定した版 | 走査に当たった関数 |
| --- | --- | --- |
| musl (git.musl-libc.org) | commit `7813e9119eb5fe681b6750b8a033a0490bca0941` | 13 |
| SQLite (sqlite.org) | 3.55.0 / check-in `c63252be05c68d554991a6c822b67595ea358916c16f2c27d1c611000e56a985` / zip SHA-256 `253298b330bb5c78035db3334610b7aad3f03f92f6079a667ab22d58e3c91a8f` | 123 |
| zlib (zlib.net) | 1.4 / tar.gz SHA-256 `02dd159783677a749c04adbdd02b55b8a2bcc7e054f51b76b549199a916ad584` | 4 |
| curl (curl.se) | 8.24.0 / tar.xz SHA-256 `fc2186817a3966cc99567da5d7284bcd5ed0538d654a634f666ebeeeebe4b174` | 115 |
| git (git.kernel.org) | commit `dec13ab65fd1479d0d70a320aeac692fd289dcf2` | 247 |

SQLite・zlib・curl は配布アーカイブで固定した。zlib と curl の commit は調べていない。
走査は字句的で、マクロ経由の確保や「確保だけ」の関数は漏れる（`tools/scan.py`、結果は `scan.tsv`）。

## 候補

| 候補 | ライセンス | 監査が難しい箇所 | 現行Pankの見込み（仕様と既存テストから） |
| --- | --- | --- | --- |
| musl `src/search/insque.c:8-33` `insque`/`remque` | MIT | 隣のノードが生きていることを型も引数も示さない | 関数のままでは止まる。呼出し側に展開すれば通る |
| musl `src/thread/pthread_attr_setstacksize.c:3-9` | MIT | 1つの比較が、符号なしの折返しで下限と上限を兼ねる | 通る |
| curl `lib/slist.c:50-100` `curl_slist_append` | curl | 失敗時に元のリストの責務が呼出し側に残る。文字列は可変長 | 可変長の確保が無く、書けない |
| curl `lib/llist.c` `Curl_node_take_elem` | curl | 先頭・末尾・件数・逆参照の同時更新 | リストとノードの相互参照型が Deferred（仕様 §16.3.2） |
| musl `src/search/hsearch.c:103-116` `__hcreate_r` | MIT | 固定長と可変長の2段の確保と巻戻し | 可変長の確保が無く、書けない |
| SQLite `ext/vec1/vec1.c:1428-1438` `vec1MutexCreate` | public domain | 初期化に失敗したときの解放 | pthread を呼べず（FFIなし）、書けない |
| zlib `inflate.c:1346-1394` `inflateCopy` | zlib | 2段の確保と、複製元を指す内部ポインタの付替え | 可変長、配列内ポインタで書けない |

## 選んだ2件

- **T1 `pthread_attr_setstacksize`** — 「書けそう」。失敗しうる更新と借りた参照と数値範囲を含み、外部依存がない。
- **T2 `insque`/`remque`** — 「途中で止まりそう」。元のポインタの結線を保つことが契約そのもので、製品仮説の中心に当たる。
  どちらも走査ではなく、参照の受渡しとして別に選んだ。走査に当たった関数で外部依存も可変長確保もないものを、候補の確認では見つけられなかった。

**Cが選ばれている理由。** 両方とも libc の公開関数で、C の ABI とヘッダで提供することが要件になる（POSIX の `<pthread.h>`、`<search.h>`）。
musl の README は「軽いコード、低い実行時の負担、正しい使い方のもとでの強い fail-safe 保証」を目標に挙げる。
利用者側の需要は調べていない。

## T1 の契約

`set(a, size)`。`a` は有効な属性への書込み可能な参照。O(1)、確保なし。

| 入力 | 戻り値 | 対象 |
| --- | --- | --- |
| `size < 2048`、または `size - 2048 > SIZE_MAX/4` | 22 (EINVAL) | 変わらない |
| それ以外 | 0 | `stackaddr = 0`、`stacksize = size`、`guardsize` は変わらない |

正例は 0、2047、2048、2048+SIZE_MAX/4、その次の値の5件。対象は 64 ビット。
C の ABI（56バイトの union）は Pank では再現しない。比べるのは操作の契約だけで、差し替え可能とは数えない。

| 対照 | 内容 | 契約違反か |
| --- | --- | --- |
| K1 | 下限の判定を消す | C では折返しのため値は正しい |
| K2 | 判定の前に `stackaddr` を書く | 違反（失敗時に対象が変わる） |
| K4 | 寿命の終わった対象を渡す | 違反 |

## T2 の契約

- ノードは利用者が1個ずつ確保する。`next`/`prev` は実ノードのアドレス。追加の確保・表・添字は使わない。
- `insque(e, pred)`: `pred` が無ければ両リンクを空にする。あれば `pred` の直後に `e` を入れ、元の次ノードの `prev` を直す。O(1)。
- `remque(e)`: **`e` だけを受け取り**、両隣を直接つなぐ。O(1)。`e` 自身のリンクは変えない。
- 解放は行わない。切り離した後の解放は利用者の責務。
- 利用者: a, b, c を順に確保。a、c、b の順に入れて a-b-c を作る。b を切り離して解放し、a と c を読んでから c、a の順に解放する。
- 1・2・3回目の確保失敗では、それまでに得たものだけを解放して正常終了する。

| 版 | 内容 | 契約を保つか |
| --- | --- | --- |
| `t2_fn` | 2関数をそのまま関数にする。全ノードが1つの LifetimeDomain を共有する | 保つ（ABIを除く） |
| `t2_helper` | 隣は呼出し側が求め、書込みだけを関数に渡す | **縮小版**。`remque(e)` の形を失う |
| `t2_inline` | 全操作を利用者の中に展開する | **縮小版**。関数の境界を失う |

| 対照 | 内容 |
| --- | --- |
| `leak` | 切り離した b を解放しない |
| `leak_on_failure` | 3回目の確保失敗で a を解放しない |
| `double_free` | b を2回解放する |
| `use_removed` | 解放した b を読む |
| `free_without_remove` | 切り離さずに b を解放し、a.next から読む |
| `half_unlink` | `remque` が `next.prev` を直し忘れ、c.prev から解放済みの b を読む |

## 測り方

- Pank: `--check` → `--emit-c17-to` → `gcc -std=c17 -O0/-O2 -Wall -Wextra -Werror` → 実行。確保失敗は `--wrap=malloc,aligned_alloc,free` で起こす。
- C: `gcc 13.3.0 -std=c17 -Wall -Wextra` の警告と、`-fanalyzer` の既定の予算・広げた予算。`-O0` と `-O2`。
  元のコード、元のコードを別の翻訳単位に置いた形、分割版を測る。
- 契約違反の対照は静的にだけ測り、実行しない。

## 予測

| 対象 | 予測 |
| --- | --- |
| `t1` | native まで通る |
| `t1_k1` | CHECK で引き算の前提を拒否 |
| `t1_k2` | Pank も C も検出しない |
| `t1_k4` | CHECK で拒否。C は警告なし、または analyzer だけ |
| `t2_fn` | CHECK で停止。引数のポインタから読んだ隣の生存を示せない |
| `t2_helper` / `t2_inline` | native まで通る |
| `t2_inline_*` 6件 | すべて CHECK で拒否 |
| C の T2 対照 | 1つの翻訳単位なら analyzer がおおむね検出。関数が別の翻訳単位なら、`leak` と `free_without_remove` と `half_unlink` は検出しない |
