# Track P メモ

**独立Rは、このメモを読まない。**

## 第36回の型と診断（古い専用のCの道、#2701、#2696、2027-01-03 JST）

- **mainに入った物**： 古い専用のCの道を消す変更と、 #2701 の最初の直し（ [PR 2705](https://github.com/wakairo/NewLang_Compiler/pull/2705) 、 [PR 2708](https://github.com/wakairo/NewLang_Compiler/pull/2708) にまとめて `c28f1939` ）。
- **同じくmainに入った物**： 受理した `ref` と `ptr` の出る所の全部にCを出す直し（ [PR 2709](https://github.com/wakairo/NewLang_Compiler/pull/2709) の中、[まとめ](https://github.com/wakairo/NewLang_Compiler/issues/2701#issuecomment-8309598457) ）。記録4,766個の削除と、誤受理 #2713 の直し（ [PR 2712](https://github.com/wakairo/NewLang_Compiler/pull/2712) ）。
- **誤受理 [#2713](https://github.com/wakairo/NewLang_Compiler/issues/2713#issuecomment-8312122036)（0.7 と 0.7.1 にも有る）**： くり返しの関係の証明が、 `bool` の引数を「長さ0の範囲」と読み、偽の関係からくり返しの出口を全部「来ない」とした。 `linear_span` は、範囲と `HeapArray` 以外を断る。**数を取り出す関数は、知らない型で0を返さず断る。** 前の版と比べる表では見つからない。正解と比べる表（ `tests/p2713/run.py` ）が要る。失う正しい物が1種類残る（種78、 `if (b)` の中で2ずつ進むくり返し）。
- **0.7.2 の候補**： NewLang_Evidence の branch `claude/project-thread-rlupfl` の `p2713_release/` 。公開はオーナーが決める。
- **深い呼出しで落ちた原因**（ [#2696](https://github.com/wakairo/NewLang_Compiler/issues/2696#issuecomment-8310122701) ）： 1回だけ要る4,096個の配列を、コンパイラが、開いている呼出しの枠の全部に入れていた。Clangの Release が一番多く使う。大きな配列を持つ補助の関数には `NL_OFF_THE_STACK` を付ける。 `-Rpass-analysis=stack-frame-layout` で、どの変数が大きいかが分かる。
- **CIで落ちて分かった、pushの前に見る物**： (1) Clangで組む。(2) `ctest` の外で名指しされた試験（workflowと `ci/minimum/` ）。(3) 遅いCIでの90秒の上限。(4) 知らないファイルが入っていないか。(5) mainを取り込んだ後か。mainは「枝が最新である事」を求める。

## 第36回の前の型と診断 #2596 の4（古い専用のCの道を消す、2027-01-02 JST）

- **候補は組めた、mainには入れていない**。枝 `claude/project-thread-rlupfl` の `3ce007f3` （4つのcommit、親 main `7d3e04ad` ）。[報告](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8305318814) 。F・Tとも可（Tは43,224本で差0）。第36回で単独のPRにする。
- `src` と `include` が33,617行減る。読みは1回だけになり、時間は0.92倍。P本線の `1d2f003f` を上に載せた版（ `62e3832c` ）も同じ束に入れた。入れる順は、この候補が先。
- **消した試験の代わり**は `tests/p2596/kept.py` （2,512本の判定、番号、値、確保の失敗）。値は消す前の版から取ったので、落ちたら期待値を取り直さず、まず原因を見る。
- **落とし穴**
  - 「専用の道だけの試験」に見えて、片方の段だけが古い物がある（ `p2175_ordinary_if_edges` 、 `p636` など約20本）。丸ごと消さず、古い段だけを外す。
  - 診断が2つあるソースでは、古い道と一般の道が別の誤りを先に言う。番号が変わった時は、前の誤りが見逃されていないかを、ほかの誤りを除いた例で確かめる。
  - 終了コードだけでなく、 `tests/p2476/specialized/loans.py` のように番号を見る試験が残る。番号を変えたら全件を流す。
- **残り**：分かりにくくなった診断15本（一般の道の改善として別に直す）。無い型の名前は、最初の所でなく後の所を言う事がある（mainも同じ）。 `tests/` の読まれない記録が約200 MB→ 下の節。
- 道具と表： NewLang_Evidence の branch `claude/project-thread-rlupfl` の `p2596_old_route/` 。

## 第36回の前の #2701（案内で答えが変わる、内部エラー、Cが出ない）と、読まれない記録（2027-01-02 JST）

- **候補は `798f7c6e`**（ `3ce007f3` の上の4つのcommit、mainには入れていない、F・Tの判定待ち）。[報告](https://github.com/wakairo/NewLang_Compiler/issues/2701#issuecomment-8306769000) 。P本線の4つと重ねた版、記録を消すcommitは、Evidence の `p2596_old_records/candidates.bundle` 。
- **案内を変える時の決まり**：文の前へ式を出す案内は、評価の順を変える。同じ文の先に気付ける物があれば、式の場所のブロックにする（ `first_in_statement` ）。 `loan_write` は変数の名前の値も変える。確かめ方は、**案内の文を機械で当てて動かす**事（ `tests/p2701/advice_keeps_order.py` 、全部は引数の最後に1）。
- **受理した物は必ずCになる**か：検査が持っている決まりだけをCの側で見る。 `tests/p2701/accepted_is_emitted.py --all` で6,370本。
- **残り**：配列の要素の `ref` を、ブロック、 `if` 、 `loan_read` の値として出す形は、受理されてCが出ない（mainも同じ）。受け取る側5つ（ `copy_call_read` 、 `copy_call_change` 、 `copy_call_item_input` 、 `copy_call_element_actual` 、 `copy_call_matched_element` ）が、名前か `element` だけを見るため。
- **読まれない記録を数える時の落とし穴**：試験が開いた物だけでは足りない。CMakeの段、Pythonの `import` （ `__pycache__` があると `.py` は開かれない）、CIだけの物（T991）がある。消した木を新しく組み、全件を流して確かめる。[報告](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8306881792) 。

## 第35回の型と診断、守りの試験 #2687、#2689、#2557（2027-01-02 JST）

- [PR 2694](https://github.com/wakairo/NewLang_Compiler/pull/2694) は main `58115127` に入った。F、Tは可。診断を変えたら、pushの前に `ci/minimum/corpus.py` も流す（手元のCTestには無く、CIを1回落とした）。
- **気付けない守り**：第34回の2つの規則で、外しても試験が気付かない守り15個を調べた（ [表](https://github.com/wakairo/NewLang_Compiler/issues/2687#issuecomment-8299412179) ）。12個は `tests/p2657/guards.py` が狙いの理由で落ちる。L7は外しても答えが同じ、L8は到達しない、L14は呼ぶ所の検査が先に見る。この3個も「要らない」とは言えない。
- **守りの試験の作り方**：(1) 守りに来たら言う版で、来る例を先に探す。(2) その例を小さくする。(3) 呼ぶ側やCの生成が先に断らない形にする。L13は定義だけが誤って通り、Cの生成が断る。
- **終える権利の仮引数**：関数が `loan_exclusive_read` の中から受け取った排他の `ref` を `destroy` できる（§18.1c）。型は `ending_domain_ref` 、Cは `copy_call_ending_type` 。呼出しは全部、本体を開く。
- **`main` の無いソース**に実行するCを頼むと、 `C17-ENTRY-SIGNATURE` （終了コード4）が `--emit-c-library` を案内する。受理は変えていない。
- **試験の分割**：ASanで45秒を超える物を分けた（ [一覧](https://github.com/wakairo/NewLang_Compiler/issues/2689#issuecomment-8299507799) ）。凍結した `tests/p1123/safety.c` はハッシュを照合する試験があるので変えない。CMakeが写しを作って分ける。
- 残り：`take` を関数の中で使う形と、読んでから終える関数。Fが足した、外しても違いが出ない守り3個（「まだ分からない」）。深い入れ子で、コンパイラがスタック8 MBを使い切る件（gcc 14のReleaseの `p11_limits` ）。
- 残り（遅い試験）：ASanの `p2567_deep_pairs-2` の最後の2つの部分。1つのプログラムを1回検査するだけで、手元で19秒と27秒かかる。例を小さくすると弱くなるので、分けるのではなく検査の方を速くする。
- 道具： branch `claude/project-thread-rlupfl` の `p2557_recursion/cycle35-guards/` 。

## 第34回の型と診断 #2676（2027-01-01 JST）

- [PR 2682](https://github.com/wakairo/NewLang_Compiler/pull/2682) 。Bの #2677 （ `--assurance` と `--c-map` ）も、別のcommitで入っている。採否は、そのPRで確かめる。 [原因と直し](https://github.com/wakairo/NewLang_Compiler/issues/2676#issuecomment-8281862411) 、 [数](https://github.com/wakairo/NewLang_Compiler/issues/2676#issuecomment-8282957509) 。
- **受け取った `ptr` と `LifetimeDomain` の組**は、学んだら仮定に入れ、定義を最初から検査し直す（ `check_definition_governed` ）。使った所で学ぶだけだと、腕やくり返しの合流で食い違う。呼ぶ所は前から組を確かめる。
- **検査は通るのにCが止まる形**の原因は `nl_integer_guard_parent` だった。持ち主の直和の `match` を越えると、外の `if` の事実を忘れていた。
- **内部エラー**の原因は、詰め直した後に残る前の中身の記録（ `definition_allocation` ）。
- **長い試験の分割**は `newlang_add_parts` （ `CMakeLists.txt` ）と `tests/support/parts.py` 。環境変数は `ENVIRONMENT_MODIFICATION` で渡す。 `ENVIRONMENT` は後で上書きされる。
- 残り：組の数だけ検査し直す（5組で0.48秒）。 `ptr` を受け取る再帰。分けていない `_oom` の4本（ `p1123` 、 `p1133` 、 `p1188` 、 `p1193` ）。
- 道具： branch `claude/project-thread-rlupfl` の `p2557_recursion/cycle34-received/` 。

## 第36回の要約 #2596、#2703（linkの語、記録の突き合わせ、2027-01-03 JST）

- **順3は [PR 2709](https://github.com/wakairo/NewLang_Compiler/pull/2709)** （先頭 `2751d8b2` ）。 F・Tとも可、必須CIは全部成功、Cのmerge待ち。 [締めの数と限り](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8311990677) 。
- **中身**：置いたlinkの語（行8-2）、記録の突き合わせ、 `if` で選んだ `ptr` のC、重なり方ごとの検査（Mの作）、くり返しが運ぶlink（候補は「同じ」でなく「含まれる」で見る）、 #2710 の直し（P本線の作）。
- **記録の突き合わせ**： `function_summary_internal.h` の `world_end` と `told_fact` 。世界が終わる所で、替わった場所に記録があるかを比べ、無ければ「効果は分からない」へ落とす。見えるのは「替えたのに記録が無い」だけ。「中身が違う」記録と、何も替えない「 `ptr` ができる」の記録は見えない。記録する所を足したら `cycle36_facts/forgotten_each.py` を流す。
- **本体なしの版**： `cycle36_links/no-bodies-order3.patch` 。組み方は `NL_SUMMARY_ENTRIES=ENTRIES_ALWAYS` と `NL_SUMMARY_RETURN=RETURN_NEVER` 。重なり方ごとの検査の間だけ、その定義の本体を戻す。戻さないと落ちる。
- **他の人の直しを重ねる時**は、 `.unit` の試験も流してから押す。公開のCのAPIで型を作る古い試験があり、リポジトリの3,063本では気付けない。
- **残り**：行17と19-2、行6-1、行9（ `byte` の積）、8通りを300回並べた形の時間1.54倍（M）、 `ptr` ができる記録の突き合わせ（第37回）。
- 道具と表： NewLang_Evidence の branch `claude/project-thread-e26tky` の `cycle36_links/` と `cycle36_facts/` 。

## 第35回の要約 #2596（2027-01-02 JST）

- **mainに入った物**：番号・長さ・ `byte` （PR 2685）、前提の記録と運び（PR 2690、監査だけ）、古い専用の道を外す（PR 2691）、段3（[PR 2695](https://github.com/wakairo/NewLang_Compiler/pull/2695) 、main `5c39e197` ）。独立Rは合格（誤受理0）。
- **段3の作り**：関数が `ptr` か `LifetimeDomain` の `ref` を受け取り、何も終わらせず、linkの無い値を返し、当たり前とした事に全部名前が付く時、呼ぶ側がその前提を全部示せれば、本体を開かず要約で決める。示せない時は本体を開き、断る理由にしない。監査は本体も歩いて比べる。入口は `src/entry_premise_internal.h` の `premises_suffice` 。
- **落とし穴**
  - **記録のための名前を、「同じ物か」の判定に混ぜない。** 最初の版はこれで正しいプログラムを断った。乱数63,000本では出ず、既存の試験が見つけた。「失う受理0」は、手元の全件の試験の後に書く。
  - 呼んだ後に根とDomainについて知る事を、本体を歩いた時と同じにする。忘れると誤って通す。
  - 段3の守り24個のうち17個は、外しても違いが出ない。「まだ分からない」と数え、外さない。
  - Cは `ptr` もDomainの `ref` も渡せないので、段3の関数を呼べない。条件を広げる時は、Cの入口が前提を示せない事を先に考える。
- **47行の状態**は `CLASS_STATES.md` 。未確認は27行。行3と行5は段3で「済み」になった。
- **残り**
  1. **行8-2（第36回の先頭）**：呼んだ後のlinkは「前の値か、置いた値」。設計とFの見つけた危ない所は `LINK_WORD.md` 、悪い例はFの `f2665/cand35.py` 。
  2. **(a) 変数を指す `ptr` を、関数の中で `loan_read_ptr` で借り直せない**：[見立て](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8302048028) 。Mの仕様の判定が先。呼ぶ側で借り直して `ref` を渡せば、今も書ける。
  3. **(b) `if` で選んだ `ptr` を借り直せない**：行8-2と同じ「候補のどれか」の語。一緒に見る。
  4. 古い専用のCの道：頼る物は99本から0本になった。コードは残っている。消す時は `old-route/ordinary-only.patch` で確かめる。
  5. 深い呼出しでコンパイラが落ちる（#2696）。 `byte` との積を持ち主と取り違える形（行9、 `tests/p2155/source/byte-call.nl` ）。 `P3-INTERNAL` が出る1本（Fの `f2665/internal35.nl` ）。
- 道具： [`cycle35_premises/`](https://github.com/wakairo/NewLang_Evidence/tree/claude/project-thread-e26tky/cycle35_premises) （READMEが入口、段3は `STAGE3.md` ）。

## 第34回の要約 #2596（2027-01-01 JST）

- **mainに入った物は1つ**：使えない要約を監査が「不明」と言う（[PR 2681](https://github.com/wakairo/NewLang_Compiler/pull/2681) 、 `c62b9eaf` ）。
- **数**（[締めの表](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8283195739) ）：本体への復帰を禁じても、リポジトリの94.5%、乱数などの90.1%がCまで通る。誤受理0。残りの6割は持ち主・link・ `ptr` を渡す関数、3割は数の関係。
- **第35回へ送った候補**：番号と長さ（12a）と `byte` 。 `lengths-candidate.patch` が `c62b9eaf` にそのまま当たる。Fは可（2回）、Tの判定は止めた。1,490件の試験は通った。撤回の条件：もう1種類嘘が見つかったら関係ごと外す。 `byte` は別に残せる。
- **取り下げた物**：持ち主を終わらせる関数の要約（ `ends` 、 `hands` ）。誤受理4種類。**型から決まるのは効果だけで、前提は決まらない。**
- **その直し方が分かった**：定義の検査が「当たり前とした事」を記録する。記録する所は `govern_symbolic_root` 、 `match_definition_allocation` 、 `custody_model_payload` 、 `checked_allocated_ref` の `abstract` の枝、Domainを閉じる所、Storageの大きさ。入口の値に名前を付け、値の写しが運ぶ。[監査だけの試作](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8283081101) 。
  - **書く名前と、ほかの名前が同じ根を指さない事も前提に要る**（5種類目の反例。 `q.next` に書いてから `p.next` をたどる）。
  - 残り：経路ごとの前提、呼び先の前提を写す事、効果を呼ぶ側で忘れる事。くり返しでたどるlinkには名前が付かない（本体を開く）。
- **古い専用の道**（リポジトリ23本、乱数76本）。第35回で実装した（[Cの裁定](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8283005441) ）： `uintptr` と `Array<Option<u8>,4>` は一般の道へ（ `old-route/coordinates.patch` ）。 `array_element` は断って案内する。 `unit` 以外を返す `main` は、実行するプログラムのCを作る時だけ断る。
- **監査の偽の警報**：来ない腕で持ち主を終わらせると、mainでも `SUMMARY-WRONG` と言う。直していない。
- **落とし穴**
  - 要約の本体の中で `assert` した事は、呼ぶ側へ届かない。 `if (条件) { v } else { assert(false); v }` なら届く。
  - 自分の乱数の集合で「誤受理0」でも、反例の形が集合に無ければ何も言えない。反例の形を先に作る。
  - 検査は要約で済んでも、Cの生成で本体に戻る物がある。Cの生成は入口から検査し直し、持ち主の引数を作れない。
  - 印の無い起動と `--check` は別の条件。 `main` の無いファイルは前の方だけで断られる。数を比べる時は揃える。
  - 管理者権限だと `p694_named_output` が落ちる（環境の差）。試験の途中で作業場所のヘッダを変えると `p2175` が落ちる。
- 道具： [`cycle34_summary/`](https://github.com/wakairo/NewLang_Evidence/tree/claude/project-thread-e26tky/cycle34_summary) （READMEが入口）。

## 第36回の本線 #2596 の2（持ち主の語B〜D、要約だけからのC、#2710、2027-01-03 JST）

- **mainに入った**：語B〜Dと、要約だけからのC（順4、[PR 2714](https://github.com/wakairo/NewLang_Compiler/pull/2714)、main `daaf8415` ）。F・T可、独立R合格（負例24本の誤受理0）。その前に、土台と語A（PR 2708）、 `match` の腕の早い `return` の誤受理 #2710 の直し（PR 2709 の中）も入った。
- **数**（本体なしの版で断る正しい例）：Tの353本のうち105本、うち101本は行7-2の1つの作り物の関数。リポジトリの65本のうち35本。
- **次の回の最初の候補**：持ち主の直和を受け取る関数の語（35→24）。Evidence の branch `claude/project-thread-ie821s` の `cycle36_owner_words/word_sum/` 、枝 `owner-sums-next` （親はmainに入った `def61e80` ）。全件の試験661本は合格、F・Tの審査はまだ。限りはREADMEに書いた（本体なしの版で、検査は通るがCの入口を作れない形が残る）。
- **残る弱い所**：守り60、63〜66は、試した形では、外しても誤受理になる例が見つかっていない。「無い」と示したのではない。60は負例が未試行、65は止めている所が未特定。表は同じ所の `doors/` 。
- **その次**：linkの入った根を作る関数、腕ごとの世代の違い（1つの腕で持ち主を作り直し、別の腕が早く `return` する形）。
- **教訓**：全件の試験が終わる前にPRを出さない。基準と候補の両方が誤る物は、正解つきの表で別に数える。

## 第37回の先行着手、本線 #2596（2027-01-03 06時 JST、mainには入れていない）

- 候補は2つ。Evidence の branch `claude/project-thread-ie821s` の `cycle37_followed_roots/` に、枝 `followed-roots` （直し1だけ）と `owner-sums-next` （1＋持ち主の直和の語）。F・Tの審査はまだ。
- **1**：関数がlinkの先を読んだ後、根を全部終えてもDomainを終えられなかった（ `P3-GOVERNED-ROOTS-LIVE` ）。定義が置く仮の根を、別の生きている根と数えたのが原因。独立Rの落とした題と同じ形かは、原本の公開待ち。
- 1だけの版の全件の試験は流し切っていない。全件662本は1＋2で合格。1だけを先に出すなら、流してから。
- **残り**：1の形は本体なしの版では通らない。持ち主の関数にも、重なり方ごとの要約が要る。
- 落とし穴：定義で必ず断れる誤りを、呼ぶ所まで遅らせない。 `p2596_premises` が気付く。
- 落とし穴： `nl_sem_new_value` は `carrier` を書き直す。終えた値は、作った後に `nl_sem_end_value` を呼ぶ。

## 第36回の前の本線 #2596 の2（持ち主と `LifetimeDomain` の要約、設計の第2版と、先に済ませた3つ、2027-01-02 JST）

- **語Aの候補ができた**（2027-01-02 22時 JST）。先頭 `3b49c96b`、親 `ac5638ac`（F・T可の `1e629612` を `3ce007f3` の上に載せ直した物）。Evidence `claude/project-thread-ie821s` の `cycle36_owner_words/word_a/`（README、bundle、本体なしの版のpatch、道具）。投稿は #2596 issuecomment-8307153570。審査（F・T）とCの裁定（本体なしで60本、線63に3本足りない）を待つ。次は、行8-2を重ねた版で本数を数え、語Bへ。
- 語Aの教訓：(1) 生成Cの字が違ったら、順番だけに見えても原因まで追う。Cを作る段が2度働き、メモリが最大2.5倍になっていた。(2) 守りを外しても集合が気付かない時は、語そのものを比べる試験を作る。(3) 足りる本数の見込みは名札で数えず、本体なしの版で流して数える（70本は60本だった）。(4) 長い関数（199回）も毎回測る。
- **先に済ませた3つ**は newlang_compiler の枝 `claude/project-thread-ie821s`（親 main `7d3e04ad`、先頭 `1e629612`（最後のcommitは、作らない変種がある直和のmatch。来ない腕も、来る腕と同じに検査する））：`3aa2fdb5` 特別扱い3つを消す、`428002b0` 2つの変種がどちらも持ち主を運ぶ直和、`421859c3` 作り直した根を世代で見分ける。報告は #2596 issuecomment-8304969934。mainへのPRは第36回の開始の後。Tの43,224本とFの確かめ待ち。
- 直しの要点：`nl_custody_sum_cases` は持ち主の変種を「集合」で返す。`Check.symbolic_owner_roots` が、受け取った根の最後の世代。これより後の世代は、関数が自分で作った根。
- 試験：`tests/p2657/selected.py` と `guards.py`。乱数は Evidence の `cycle36_owner_words/sums36.py` と `reborn36.py`（正解は手書きのモデル）。
- 残り：終える時の前提の記録で世代を見る所は、外しても落ちる試験が無い。Fの指摘で、くり返しの仮引数を作る `enter_replaced_owner` も変種の集合にした（乱数 `sumloop36.py`）。
- 設計と道具は Evidence branch `claude/project-thread-ie821s` の `cycle36_owner_words/`（`OWNER_WORDS.md` が入口）。投稿は #2596 issuecomment-8302790499。mainへは第36回の開始まで入れない。
- 案：要約に出口の一覧を書き、呼ぶ側は「条件の分からない `if` の腕」として今ある操作でなぞる。
- 次：FとMの見落としの確かめ、Cの答え2つ（特別扱い3つを先に消すか、直和の内部エラーを2の中で直すか）、1番がF・T可になってから実装。
- 落とし穴：終えて作り直した根は、前の根の場所の番号を引き継ぐ。「受け取った根か」は世代も比べる（`P8-RELATIVE-DOMAIN` の原因）。

## 第35回の本線 #2687・#2688・#2689・#2693（くり返しで取り替える、2027-01-02 JST）

[PR 2692](https://github.com/wakairo/NewLang_Compiler/pull/2692) の `80588cf0` が main に入った（第35回の最後のmainは `5c39e197`）。独立Rの題2は、正しい10本が全部通り、誤り8本を全部断った。道具は Evidence の branch `claude/project-thread-ie821s` の `cycle35_fields/`。報告は #2688 issuecomment-8298779672、#2689 issuecomment-8298779896。

- **`HeapArray` のくり返し**：専用の道は無い。番号を持たない値なので、数や struct と同じ道で運ぶ（`nl_control_value_slot`）。長さは、入口と全部の `continue` で言える範囲だけが残り、閉じる所の `package_includes` が確かめ直す。`Option` と直和の中は断る。
- **所有者の隣の数**：取り替えた積のCopyの欄は、入口と全部の `continue` で合わせる（`join_owner_copy_fields`）。番号が入口と同じでも、欄が違えば別の値（`same_members`）。
- **mainにあった誤受理 #2693**：第34回の私の `7af13199` が入れた。`break` の合流が番号だけを見て、入口の古い数を返した。配布版の0.7と0.7.1には無い（組み立てて流した）。
- **入れ子の時間**：内側のくり返しが、毎回「取り替えない」前提で始めて失敗し、やり直していた。今は、どの仮引数を取り替えるかだけを、いちばん外のくり返しの間覚える（`ReplacedLoops`）。外れか失敗なら、印なしで検査し直す。1段ごとの増え方は3.6倍から2.75倍。残る2.75倍は、数だけのくり返しにもある。
- **どちらの道へ行くか**（`replaceable_owner`）：入れ子の中と、Domainを外に持つ積は、同じ持ち主の組み直しでも「取替え」の道。入れ子では、前は腕の順で受理が変わった。

落とし穴:
- 持ち主を関数の引数で受け取る例だけでは、#2693 を見落とした。「同じ関数の中で確保する」形と、必ず両方を流す。
- mainが通して候補が断る物は、失う受理と決める前に、値を大きく替えた版もmainへ流す。mainが間違った理由で通していることがある。
- 欄の一覧は「入る時、次の周、出る時」の3つに分ける（Cの裁定）。正しい例が通らない欄は、誤りを断っても、まだ試していないと数える。
- 守りを入れたら、守りを外した版で試験が落ちるかを見る。長さの範囲の守りには試験が無く、Fが見つけた。
- `tests/` に `.nl` を足したら、`ci/minimum/corpus.tsv` に行が要る（`corpus.py BIN --record`）。手元のCTestでは分からない。

残り（どれも断る側。次の回へ）:
- 入口の範囲が狭く、`continue` で小さい値に替わる数（Tの912本の中の4本。Cが例外と認めた）。範囲を1回だけ広げて残せば通る見込みだが、試していない。
- 直和の中の積が持つ数。`bool` の欄をくり返しで替えて、後で頼る形。入れ子の積の中の `HeapArray` をその場で入れ替える形。くり返しごとにlinkの先が変わる形。
- Domainを外に残す持ち主で、くり返しの前に写した `ptr` を後で使う形（Tの135本の中の10本。mainも断る）。

## 第34回の本線 #2657（合流、退出、くり返しの仮引数、2027-01-01 JST）

候補は branch `claude/project-thread-ie821s`（Compiler）。道具は Evidence の同じ名前の branch の `cycle34_exits/`（READMEが入口）。詳しくは #2657 issuecomment-8283349971。PR 2683 の `9b8853e2`（仕様のPR 2680を含む）が main `f0115b33` に入った。締めは #2657 issuecomment-8286097207。

**規則は1つ**: 渡す持ち主を辺の世界から取り出し（`take_selected_owners`）、残りを結果の無い合流として合わせ、1つの値として戻す（`issue_selected_owner`）。`if`、`match`、確保の `match`、`break`、`return`、関数の末尾が全部ここを通る。`OWNER-SELECT-DEFERRED` は無くなった。

- **くり返しの仮引数**（`enter_replaced_owner`、`project_replaced_owners`）: 最初は普通に検査する。`continue` が別の持ち主を渡したら、`replaced_owners` の印を付け、入口からやり直す。その周の仮引数は「新しい、ひとそろいの持ち主」。値番号を入れ替えるとCの側が壊れるので、仮引数には新しい値を使い、ヘッダは `operands` に元の値を持つ。
- **外側のDomainの持ち主**（`{ ptr, Allocation }`、`nl_shared_owner_fields`）: 同じ規則で、発行する根を外側の同じDomainに置く。定義の検査では仮引数のDomainが分からないので、`assumed_governor` が仮定し、呼出しごとに本物を確かめる。
- **来ない腕**に専用の道は無い。自分の持ち主を1つ持つ普通の腕として検査する（`function_arm` の `issue_whole_owner`）。

落とし穴:
- 終わった場所の番号は、辺の `places` の外を指すことがある（`fresh_symbolic_domain_place` の範囲外の読み）。新しく `break` の道を使う時は、必ず確かめる。
- 受理を広げる時も、失う受理が出る。包み2つを `if` でそのまま選ぶ形は、条件と中身の対応を覚える前の道でしか通らない形がある（`shared_owner_kept`）。Fの `chosen.py` の `own2` だけが見つけた。
- 検査とCの生成は別々に「選ばなかった持ち主が終わった」を確かめる。Domainだけを選んだ方が引き継ぐ形は、Cの側だけが断っていた（`copy_call_closed_owner_beside` で直した）。受理を広げたら、部品をばらして受け取る関数でも `--emit-c-library` まで流す（Tの `received.py`）。
- 新しい試験は、pushの前にASanの組み立てで流して時間を見る。CIは手元の2〜3倍かかる（線は45秒、上限は90秒）。`p2657_shared` はCIで44.8秒なので、例を足す前に分ける。
- 番号が変わる試験は2か所に期待値がある。試験の中と、`ci/minimum/corpus.tsv`（CIのGCCとASan a1だけが見る。手元のCTestには無い）。pushの前に `python3 -B -c "import sys; sys.path.insert(0,'ci/minimum'); import corpus; corpus.compare('BIN',4)"` を流す（20秒）。
- 仮引数を「包みで受ける／部品で受ける」と「`if`／早い `return`」の軸を必ず掛ける。どちらも最後まで断り過ぎが残っていた。
- くり返しの中で断られた理由の多くは、1回目の検査の失敗。やり直しの後の理由を出す。

残り（小さい順）:
- Domainを2つ以上受け取る関数で、外側のDomainの持ち主を `continue` で取り替える形（どれが治めるか分からない）。
- 同じDomainを2つの仮引数で受け、出口ごとに別の方を使う形。くり返しの中の `return` の一部（Fの `return34.py`）。`P3-INTERNAL` で断る形（Fの `loop34.py` の `show:13001265`）。守り10個の負例。
- Domainを1つも受け取らない関数で、組み直した包みと元の包みを合流する形（仮定するDomainの名前が無い）。
- `LifetimeDomain` だけの持ち主（この規則の外）。根が2つの包み（下限の外）。
- 入れ子のくり返しの時間は、第35回で直した（上の節）。

## 第33回の本線 #2657（選ばれた所有者、2027-01-01 JST）

- **規則**：`if` が選んだ所有者は、合流の後、1つの値。何人から選んだかは `Allocation` の同一性で数える。1人なら、渡す腕の数や中身の変化によらず、その人のまま（中身は渡した腕の全部で合流）。2人以上なら、根、`Allocation`、`LifetimeDomain` をひとそろいで発行し、中身は渡した腕の全部で言えることだけを残す。次の文の形、名前、関数の境を見ない。[確認点](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8270794129)
- **場所**：検査は `src/semantic_check.c` の `take_selected_owners`（腕から取り出す）と `issue_selected_owner`（戻す）、Cの生成は `copy_call_selected_custody`、発行は `nl_raw_issue_selected_root`。試験は `tests/p2657/selected.py`。
- **下の第32回の節の「次の実装の境界」（d4とs5を、正常退出ごとの実元を保持して照合する案）は採らなかった。** 世界を道ごとに持つので、選択を重ねると倍になる。今の規則は世界を1つしか持たない。
- **結果**：[PR #2669](https://github.com/wakairo/NewLang_Compiler/pull/2669) の `8fbee0a3` が main `5b1a13b0` に入った（2027-01-01）。`match` が1人の所有者を返す合流も、同じ規則（渡す腕が1つの場合、`join_matched_owner`）にまとめた。
- **残りと原因の見込み**：[締め](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8275650402)。印だけの `match`、確保の試しの両腕、引数で受けた直和を返す `match` は、どれも `match` の合流が `if` と別の道を通るためと見ている（未確認）。第34回は形を足さず、`match` も `take_selected_owners` に通す案を勧める。
- **断るまま**：腕の中で作った、または変えた所有者を、別の所有者と選ぶ形（§18.1eのDeferred）。条件の値が分かる時だけ通っていた抜け道も閉じた。診断は `OWNER-SELECT-DEFERRED`。`match` で別の所有者どうしを選ぶ形も `ptr` では断る。Cは両方とも断る方に裁定した。Deferredの線を外すかは次の回の候補。
- **落とし穴**：(1) 腕の中で遅れて作られる形式上の裏付けがあるので、両側で終わった値は比べない。(2) 片方の腕だけが渡す時に新しい身元を出すと、前に写した `ptr` を失う。(3) 1人だけの時は、積の元の番号も戻す（入れ子の `if` が「変えた物」に見えてしまう）。(4) 終わった根の世代は、作り直しで進むことがある。Cの側は「同じ」でなく「同じか後」で照合する（Fが発見）。
- **FとTが見つけた穴**：受けた所有者の中身を変えて返す形は、どの固定の集合にも無かった。変更の前後では、Tの `table.py`（軸を全部掛けた9,057本）と `changed.py`、`carried.py`、Fの `lost69.py`、`loop69.py`、`giveback69.py`、`wide69.py`、Tの `beside.py`、自分の `given_axes.py`、`given_two.py`、`empty_sums.py` も流す。`--check` だけでなくCの生成まで比べる。持ち主無しの札を2つ持つ直和（`Gone(u8)` と `Lost`）も軸に入れる。全部の腕が前からある値を渡す時は、その値をそのまま返す（くり返しを閉じる判定が、直和の番号で比べるため）。
- **道具と結果**：[`cycle33_selected/`](https://github.com/wakairo/NewLang_Evidence/tree/claude/project-thread-ie821s/cycle33_selected)

## 第33回の型と診断 #2662、#2663、#2670の2（2027-01-01 JST）

- #2663 は [PR 2667](https://github.com/wakairo/NewLang_Compiler/pull/2667) でmainに入った（ `7cba92a7` ）。
- #2662 は [PR 2671](https://github.com/wakairo/NewLang_Compiler/pull/2671) でmainに入った（ `1eeda388` ）。規則は2つ。直和、 `Option` 、 `Result` は普通の根を指すどの `ptr` も運べる。名前のある直和はどの完成した持ち主の `struct` も運べる。Mの表との違いは13から0。数と残りは [報告](https://github.com/wakairo/NewLang_Compiler/issues/2662#issuecomment-8271434053) 。
- **型の登録は、本体を見る前、かつ型の宣言が全部完成した後。** 腕の中で初めて登録すると、受理したのに組めないCになる。完成の前に登録すると、宣言の順で答えが変わる。
- #2670 の2（くり返しが前の中身のままだと思い込む誤受理）と、入れ子の `match` （P6-NESTED-MATCH）は [PR 2673](https://github.com/wakairo/NewLang_Compiler/pull/2673) でmainに入った（ `62e6b4e3` 。PR 2672 の中身も一緒）。くり返しの先頭に残す事実は、閉じる所で全部のContinueについて確かめ直す。比べる単位は欄の無い場所ごと（まるごと比べると、要素への書戻しで正しい物を失う）。 [原因と直し](https://github.com/wakairo/NewLang_Compiler/issues/2670#issuecomment-8272381639)
- 別の値を置いてから元へ戻す形は、 `assert` かくり返しの仮引数が要る。
- 残りは [締めの数](https://github.com/wakairo/NewLang_Compiler/issues/2662#issuecomment-8274133595) 。本線の PR 2669 を合わせると、 `if` で選ぶ138組のうち125組が通る。残る13組は、本線の規則が `LifetimeDomain` だけ、 `Storage` だけの持ち主を受けないのが主な原因。
- 道具は branch `claude/project-thread-rlupfl` の `p2557_recursion/cycle33-types/` と `cycle33-kept/` 。

## 第33回の要約 #2596、#2670の1（2027-01-01 JST）

- **本体を開いた理由**を `--audit-summaries` が定義ごとに出す（[PR 2668](https://github.com/wakairo/NewLang_Compiler/pull/2668) 、 `decided` / `opened` / `asked` ）。本体を開く定義の66%は、情報の不足でなく、古い専用の読み方が原因。[理由の一覧](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8270581650) 。**第34回の先頭で丸ごと外す**（Cの裁定）。試しの差分は下の道具の `ordinary-only.patch` 。
- **#2670 の1**（配列の長さが、合流とくり返しの後に古いまま残る誤受理）は [PR 2672](https://github.com/wakairo/NewLang_Compiler/pull/2672) でmainに入った。原因は、変わった場所の一覧と、くり返しを閉じる判定（ `package_includes` ）から長さが漏れていたこと。
- **`choose` の要約**（引数のどれかを返す関数）は [PR 2674](https://github.com/wakairo/NewLang_Compiler/pull/2674) でmainに入った（ `a1e8538c` ）。 `struct` と、 `HeapArray` を持つ `sum` は本体なしで決まる。 `ptr` は今も本体を開く。
  - しくみ：値に「どの引数の整数か長さの写しか」の印を付ける（ `NLScalarBounds.from` ）。合流は両方に有る時だけ残し、くり返しの先頭と答えの使い回しでは消す。閉じる判定でも比べる。変種そのものは要約から使わない。
  - 試験で気付けない守りが2つある（ `relation_meet` の `from` 、 `symbolic_part` の来ない変種）。外さない。
- **残り**：(1) `ptr` の形。本線 #2657 が入った後。(2) 「0か、引数の数か」を返す関数（ `close_letter` ）。写しではない道が混ざると、印が消える。(3) 「配列の長さと番号」の組。どの引数の物かは言えるが、同じ引数の組だとは言えないので、 `k < 長さ` が要る所で本体を開く。
- **落とし穴**：1本ずつ起動する試験は、ASanで約5倍遅い。新しい試験は手元でASanの版でも測る（30秒以内が目安）。 `ci-full` は、札を付けた後のpushだけに効くので、1つ目のcommitでPRを作り、札を付けてから残りをpushする。
- 道具： [`cycle33_summary/`](https://github.com/wakairo/NewLang_Evidence/tree/claude/project-thread-e26tky/cycle33_summary)

## 開発主体の移動に伴う引き継ぎ（第32回）

- #2660の直後の端末消費と#2659の通常producerは実main `e1cfa1601f5236eb8a11ca0c98b0ef37f94c6fff` に限定採用済み。以前の固定候補と公開114件中32改善・82一致、756実行の証拠は下の実装履歴からたどれる。 [限定採用](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8249625069)
- #2661は通常列末尾の明示Returnを修復し、独立Fが固定HEAD `ab00de0b032039528d1f328e5fe7a4d7cab9d055` を採用可と判定した。採用後の実main `a674fc068420426734ee92a248e8a60274f27a66`、tree `1573e71bc32818179faaa1e5fb592e97a06e9938` が次の実装の基点。自然PRと実mainのFullはそれぞれ必須8/8・実16/16成功。 [採用PR](https://github.com/wakairo/NewLang_Compiler/pull/2661) · [独立F](https://github.com/wakairo/NewLang_Compiler/issues/2657#issuecomment-8268714024) · [実mainの照合](https://github.com/wakairo/NewLang_Evidence/blob/601c42ef95a8f70d0bcd99b0f99de01ad29b0d57/cycle32/c/ci/2661/main.json)
- 実装の次の境界は #2657 のd4/s5。未達の公開対照を上記実mainで再現し、呼出し時の順序付きformal束縛と、chooserの正常退出ごとの実元・現世代・他方の終端を保持し、caller側の端末を各辺で照合する。生成Cはchooserと端末を各1回。通常CHECK/C17、実行時両辺・確保失敗、負例と出力保全を固定する。#2662の完成型ptrを持つ直和は型受付の別件。 [公開観測](https://github.com/wakairo/NewLang_Evidence/tree/69bc67d342db893d76ea57fdd978eaf2a6c3a7ba/cycle32/p/paired-post-observation) · [型受付](https://github.com/wakairo/NewLang_Compiler/issues/2662)

## 第32回の実装履歴（#2657部分候補）

- 基線は `e32956140c001e4dcfa0234479d8ddaab4a70ba9`。所有引数を終了して別の実producerを返すe7を、関数正常出口で受理する部分候補 `7ef06944891ae0a125a6722e647585b17fc42e1f` / tree `fbef9472ef1ea40f08cec9ac9b17d141b2670e36` をDraftに公開。通常列にある実callの結果、現root・世代・AllocationとDomain、既存責務の終了を照合する。 [Draft #2659](https://github.com/wakairo/NewLang_Compiler/pull/2659) · [本線 #2657](https://github.com/wakairo/NewLang_Compiler/issues/2657)
- 固定114本でe1/e2/e5/e7/e8の5本が通常CHECKと厳格C17の両方で受理、他の109本は基線一致。Deferred e3は拒否を維持。5本で通常と各確保失敗4箇所を厳格GCC C17とUBSanで計50回通した。既存holdingと追加の正負はGCC通常・UBSan成功。 [再現証拠](https://github.com/wakairo/NewLang_Evidence/tree/355cca86e440122aa4dea1f3047a45cd7b66b2c9/cycle32/p/producer-exit)
- 実行時の別元合流、短絡の位置、ループからの呼出しは未達。canonicalなIF両腕とforwardするC17は既存の仕組みを使える。通常検査で同じ共通frameをもつ別ownerを結果位置の条件付き証拠に入れ、後続の消費まで実元と終了を保持する必要がある。独立R原本は別環境。採用判定と独立F/Rの固定候補はCが扱う。

- 本線の部分候補 #2660は `b51abef678038a5425225b9af8ea62fb36c1c83d`、tree `33abc30c753c5aaab17644d3661d3fcbcdf530e0`、実base `5ecfdb87`。元の各arm由来のownerを、同じworldで直後の元の端末呼出しに渡す。inline、末尾消費、直後のscalar束縛は同じ規則。消費後の選択名も通常の名前環境で範囲まで保持。既存Public 110＋定数対照4で32改善・82不変、唯一の入口差はs5。前回公開104完全一致。d1/d2と独立動的5選択は厳格C17/UBSanの756実行。関数を越えてownerを運ぶd4/s5はMの退出証拠案の対象。 [本線Draft](https://github.com/wakairo/NewLang_Compiler/pull/2660) · [固定Evidence](https://github.com/wakairo/NewLang_Evidence/tree/7516298c9e883deeb287e8e15325ff65e040f427/cycle32/p/canonical-terminal-selection)

- **明示Returnのe7追補。** #2659固定 `433eedfc28f57312f1c04fab7fe5f99aa011eb0f` から、Draft #2661 `153e374e3817baf7fd973155c5ed95f81e603bf3`、tree `0bee9c65e8e351f95386f3d0c9a66a3dceb85c17` を固定。通常列の最後の直接Return、唯一の正常退出、正規producerの同じ実結果を照合。旧formal終了と実root・Allocation・Domainはtailと同じ検査。Fの公開15対照で対象1本だけ両入口が改善し、確保全成否8組を入力1と7でGCC厳格・ASan＋UBSan各16/16。腕内・旧formal残し・複数退出は従来拒否。公開114は診断・記名出力保全・識別コメント以外のC/Hが一致。#2660は固定し、#2661の独立審査とmainの採否はCが扱う。 [Draft #2661](https://github.com/wakairo/NewLang_Compiler/pull/2661) · [固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/d3201f240fb726a41fb8be208056934412d0db8b/cycle32/p/explicit-producer-return)

- **d4/s5の別関数境界。** 二腕を通常の関数退出まで進め、s5の実元11/24・相方の終了と射影した共通frameを照合した。s5のCHECK4/4、C17検査工程4/6で値IDを発行しない観測証拠を照合。残り2件と空タグ対照の一部は、artifactの保持worldにformal位置がなく、実作業worldでは元actualと3/3一致した。必要なのはformal束縛時の順序付き証拠をHに正式発行し、二正常退出を値なしで保持できるBODY結果表現と、両退出上の後続端末の検査を実装すること。C17で実calleeと端末を各一回実行する。s5はCHECK 0/C17 P13、d4は両入口P13。 [第1観測](https://github.com/wakairo/NewLang_Evidence/tree/00e06a7f6aa10f87b44dc681067a7d6bb23e4e92/cycle32/p/callee-exit-observation) · [formalと空タグの観測](https://github.com/wakairo/NewLang_Evidence/tree/69bc67d342db893d76ea57fdd978eaf2a6c3a7ba/cycle32/p/paired-post-observation)

## 第31回の実装と #2653 の追跡（2026-12-31 JST）

Compiler実main `677dd17f97d34cbd6e2dc51e4d7571594906e103` を基点に、通常CHECKとC17の判定をそろえ、各辺の実元に照らして所有者合流と残責務を照合した。Pの固定候補は `b04f0b5aa622fcfc25c392cccef7d38630874eef`、tree `e9ba6a9d8d07302d93d98f8ad13e4c8c490cd51b`。所有者を作るループでは、成功時にその回の実元をReturnし、確保失敗Continueと通常Breakには持ち出す所有者がないことを別の退出ごとに確認した。公開104入力は通常CHECKとC17で79受理・25拒否が一致し、受理79件はstrict C17/native成功。 [第31回の指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8241379955) [統合PR #2652](https://github.com/wakairo/NewLang_Compiler/pull/2652)

- **#2653の別枝候補。** #2652の固定版 `79541b5cbd96fc00486ea168d9438142c9bd06c9` を直接の親に、ローカルで `a54624f91e739a17f2e5b36ad2008c7c7ce16068` / tree `66ac3136c6a642d590a185a19c6bf624a67a0197` を固定。関数の所有積から直接貸した配列の長さが、実呼び出しの既知Boolで先に一つに固定され、もう一方の腕を検査するときに元の選択との関係を失っていた。長さが共通のときは従来どおり元を保ち、異なるときは合流した長さがどの腕から来たかを残す。問い合わせ側と同じCopyのリテラルは、同じ経路の反対腕を除くために用いる。 [公開追跡 #2653](https://github.com/wakairo/NewLang_Compiler/issues/2653)
- **固定候補の照合。** 公開正例、直接flag版、直接lenガード版を通常CHECK・C17・strict nativeで確認。正例は両条件と最初の4確保の各失敗を注入し、解放先と回数を照合。反転Bool、無関係なBool、長短それぞれの境界外を両入口で拒否し、記名出力を保全。到達不能と分かる腕の不正な添字型も `SPAN-INDEX-TYPE` で拒否した。全追跡3,055件、GCC 14のholding通常・UBSan、および公開104件の先行判定・native一致を確認。
- **別件の観測。** `own-v5-probe-true` はこの候補でも `P13-JOIN-PRECISION`。短絡右項での独立な確保と終了を含むwhole選択の扱いはCへ報告。#2653候補の公開・独立審査・採否はCが扱う。 [公開の対照入力](https://github.com/wakairo/NewLang_Evidence/blob/f27f58167eafe85805a4d685bd2348f88dbed885/inputs/own-v5-probe-true.nl)

## 第31回の追補 — #2654と#2655

- **#2654固定候補。** 基点 `79541b5cbd96fc00486ea168d9438142c9bd06c9`、実装 `68d19ba389817ef27ef3cbe9494b7284d68acc86`、通常の実行ファイルの引数なし `main` に限定した追補 `b67fca302913ac68b6d51c344dd220582a242f50` / tree `ae7abbb1bb7b9eb0d9865ce6d0e695b079b914be`。左決定の短絡、右項の確保失敗、成功時の一時領域の一回解放、選んだ実元の継続ともう一方の終了を確認。Fの公開原本は通常CHECKと名前付きC17で終了0。CLI 3,054/3,054、holding GCC14.2とClang23.1.3 ASanが通過した。 [#2654](https://github.com/wakairo/NewLang_Compiler/issues/2654) [実測・入力・差分](https://github.com/wakairo/NewLang_Evidence/tree/a820766f82c217cba83f75e0937c04574dcaeb37/cycle31/p-2654)
- **別入口。** `68d19ba` は同じ動的所有者選択を置いたCライブラリと実験用u8 exportで拒否の段階が変わった。両入口ともCは出さず、名前付きライブラリは既存の `.c` と `.h` を保全。追補で元の精度拒否を復元し、通常のCopy値を扱う両exportは引き続き成功した。 [入口の個票](https://github.com/wakairo/NewLang_Evidence/blob/a820766f82c217cba83f75e0937c04574dcaeb37/cycle31/p-2654/observed/cli.tsv)
- **#2655は現行版内で未達。** F原本の二経路のC17はバイトで一致。別の公開対照はCHECK成功、C17は終了4で既存出力を保全する。後続 `close_letter(chosen)` の片方にだけ、0を返して解放しないVacant腕がある。共通のSealed腕はローカル番号を除いて同一で、渡された実Allocationを一度解放する。選択関数とその前の実際の一時確保・解放は同一。追加修復は到達タグを各経路の証拠から認証し、右項を再評価せず原本の実元と終端を維持することが条件。Compiler側の公開・採否はCが扱う。 [#2655](https://github.com/wakairo/NewLang_Compiler/issues/2655) [二経路差分](https://github.com/wakairo/NewLang_Evidence/blob/a820766f82c217cba83f75e0937c04574dcaeb37/cycle31/p-2654/observed/path-difference.diff)

- **#2655の後続候補。** `2828c70e61a0b930c3cf9180978dbd3b8b7587ee` / tree `4e9c7ef3c16974afb841a9620a78cbfa2e31db98` / 親 `b67fca30`。既知Sealedの元wrapperの履歴を残し、同じ実payloadの責務を新wrapperへ移す。反対腕で認証済みの空タグを加え、各経路で実所有者と両タグでの終端を確認。C生成器が各関数内で局所symbolを一対一で採番し、全経路と非計装版のC17が同じSHA-256 `3d5e38c6af4ea9f43da99706ee1f117a1bb885dd147e06d01dfe2446b7d4ffef` になった。同じSealedタグの戻り処理だけ異なる計装対照は終了4で記名出力を保全。GCCとClang ASanで公開2入力の16実行、holding両構成、CLI 3,054/3,054、コンパイラ自身のASanとLeakSanitizerを確認。Cライブラリ・実験用u8 exportは従来の判定を維持。異なる二つの空タグの対照は両入口P13。統合・独立審査・採否はC。 [後続候補の照合と一時出力](https://github.com/wakairo/NewLang_Evidence/tree/36ea0d2c7c59ec3455da17e9185bc31198e7ab20/cycle31/p-2655)

- **#2655の有限タグ版。** `b1f5a0e0ab635b464162fb4955cc33c92a7f7ab2` / tree `6fd9ecead7556f48530516a41a1171f16810a9f6` / 親 `2828c70e`。現行版内の `distinct-empty-tags.nl` が両入口0。実腕1・2は所有タグ3の元payload 14・29をそれぞれ保ち、無責務タグを既存 `nl_custody_sum_cases` の集合0x1・0x2から各0x3へ広げる。両経路と非計装版のC17はバイト一致。Vacantは0、Deniedは1をassertで照合し、Copy payload付き、両元の確保失敗、右項も失敗した対照を含むGCC/Clang ASanの22実行が成功。閉じ忘れと、同じSealedタグと解放で片方の処理だけ異なる計装対照を拒否し、記名出力保全。holding両構成、CLI 3,054/3,054、コンパイラ自身のASan+LSanも通過。 [第31回の有限タグ証拠](https://github.com/wakairo/NewLang_Evidence/tree/8ae69817584a15cea88d59eed6ccd29eaf555631/cycle31/p-2655-finite)

## 第30回の状態（2026-12-30 JST）

Compiler実main `e165edcdaee105632f821ff88d74baec78dddc5b`、tree `4cba2dcd30eab2e2a7f44d022b791cfe0b58ed9c` を基点に、P最終候補 `3d4d65f584ccf6b8ac544f544421ad39faf4fd3b`、tree `0f08e1c4a8bc2ce56892aa6b72dbb6820a3b33f2` を固定。Release frontend SHA-256は `0352aeb3d522406a3111f5b647adafd693579c4d19253aaa25d4d4c98cb5605b`。公開採否、独立F・R、自然PR Full、実main FullはCの記録で確認する。 [オーナーの方針](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8218907326) [Compiler #2651](https://github.com/wakairo/NewLang_Compiler/pull/2651)

- **単一所有者の終了と入れ子退出。** o1/o3/a05/a06とi1/i2/i5が通常CHECK/C17で受理。末尾の構文形を問わず各元の終了を検証し、入れ子の終端は各実Break・Continue・Returnの後状態と認証済みのplace投影で検証する。a07は所有者の構文制限を越えた後、任意の `u8` に1を足す範囲を証明できず、両入口で `INTEGER-ARITHMETIC-PRECISION`。
- **実出所の移転と非所有タグ。** h07/m3/m4/h09/a10が両入口で受理。元のAllocation、root世代、Domainを照合し、返さない元の終了を確かめる。h07の正常尾部と早期Returnのタグ・Copy payloadを別々に保持。h09の片腕だけ不消費はP6、合流なしで元を残すa10型はP5。既存の確保専用関数に分岐選択を広げた際のClang strict回帰は、実出所を検査する所有引数付きの関数に限ることで修復。
- **HeapArray長さ。** A2は評価済みBoolが選んだ辺の長さを使い、B4は既存の線形証明に同じ辺のBoolと配列長を渡す。成功・実確保失敗、反転・上書き・別フラグ・別owner・曖昧なtrue・短縮subspanを確認。通常検査の修復であり、関数要約への射影は次段。
- **#2270。** 検証済みreplayの存在、登録時検証、実結果と実退出の整合を維持。腕番号とbody IDの保存を削減。 [独立Fの基線判断](https://github.com/wakairo/NewLang_Compiler/issues/2270#issuecomment-8219377623)
- **固定試験。** 公開34本は両入口で21受理、13目的拒否。記名出力を拒否時に保全。Releaseの追跡3,054件一致、固定C/H整形473件、GCC/Clang/Clang ASan+UBSanのholding全件、公開17本の357 nativeを確認。 [固定Evidence](https://github.com/wakairo/NewLang_Evidence/tree/a83e242bc7d64ab30e08c6d18fcf0dbd2a7948f4/cycle30/p-ordinary)

別のHTTPS cloneで49ファイルと公開入力23本のSHA-256を照合し、復元した3パッチを基線に適用して同じCompiler treeを確認した。

[復元記録](https://github.com/wakairo/NewLang_Evidence/tree/e4b655e672ff50b7bbfd05aee90528d6aa923779/cycle30/p-ordinary-restoration)

## 第29回の状態（2026-12-30 JST）

Compiler実main `4b8cfdd806ef7efa5b803a83b4ad0ef4301286eb` / tree `0b80675c92e33c3c2cef3034d5e9dbd7f01767b2`。公開の9例と前回の基線3,043入力を回帰対照に使った。非公開R原本は独立側の管理。Compiler公開・PR・採否はC担当。 [オーナー指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8215553853)

- **m1・独立した複数所有引数。** `654214f6d691bfb984c4766334d7213289b2ca25` / tree `1be9c54189062514ad57bf9af0128fd685af1552`。定義でタグの組合せを検査し、実際の各引数の元を照合。各退出でそれぞれ元package、親root、Domain、Allocation/backingの終了を要求。直接二MATCHも通り、片方の漏れ、早期Returnの漏れ、同じ引数の再消費は拒否。固定3,044件とGCC/Clang通常・ASan＋UBSanのholdingが通過。 [固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/34a3182034bab857033cf105565390c2586bfffe/cycle29/p-independent-owner-inputs)
- **h06/h17・途中のMATCHからのループ退出。** `c35dbc9cb741cd3676987991e98ae2c247879393` / tree `90155ab0ac3ee22c8a38624ccb7b3f98986794b8` はm1の子。実退出の投影で終了済みplaceを捨てた範囲を明示し、元資源の終了照合を継続する。C17が所有MATCHから認証済みのループを辿る時は、既存の腕の退出投影で関係を照合する。両公開例のCHECK/C17、実成功と1〜3番目の確保失敗、漏れの拒否と出力保全、追跡3,046件を確認。 [固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/763549b4bc756d4c80e1fb241e1b6ff36042da5a/cycle29/p-owner-loop-exits)
- **通常Copy積の戻り値。** `71605e1319168de2ce6b0e5856cc455cffc1ea03` / tree `09cd41e64bb9ed699231794cd61cd99b01f1d110` はループ修復の子。既存の元責務の終了判定を通常Copy積の結果にも適用する追加は一行。公開Copy積入力の通常CHECK/C17・ネイティブ・確保失敗、終了漏れ負例、先行修復、3,047件を確認。 [固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/e6a5e489604197aec14de35e197e1b5fe2b6a04c/cycle29/p-owner-copy-result)
- **公開台帳の残り。** h07/m3/m4の直和再梱包、h09の選択、A2/B4の長さ相関は基線の先頭診断のまま。Copy積の結果は固定9本とは別の追加対照。Rの事前分母への追加は行っていない。追跡とビルドの結果は、独立F・自然PR Full・実main Fullとは別の確認である。

## 第23回の状態（2026-12-29 JST）

基点 `ec0fd296e54facaf55a935917cab30123d6b3306`。P の配列交換の固定候補は `236bb5dc2a1f4a77e8cc1291df684eee81f9f649`、tree `96c4d2d52af50145d55473515f0b9fe1a3fac17a`、作業先 `/workspace/scratch/cycle23-p-exchange`。Compiler の公開・統合は C が扱う。 [オーナーの選択](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8175765849)

- **配列交換の関数要約。** 要約の相対pathから実 write ref の固定フィールドに当たる配列placeを解決し、既存loanと依存を確認。交換後には新しい長さと未知の要素を持つ現在値を置き、`Exchange` のまま転送callerへ記録する。入替え、責務、実生成 C の動作は本体を基準とする。specializationの条件は従来のまま。
- **原本。** 上限4,096でV07/G07は通常CHECKとC17に到達し、GCC14.2/Clang23.1.3のO0/O2とASan+UBSanの16 nativeが成功。V07 18/18、G07 14/14確保・解放。B19は `FIELD-STALE-BASE`。S30原本も私有候補の通常CHECK/C17および8 nativeが成功し、実列は3/3。監査の `USIZE-ADDITION-PRECISION` と動的証明の未達は別に記録。最大値のカウンタ対照は3入口で拒否。 [S30 補足](https://github.com/wakairo/NewLang_Evidence/tree/9c3204821e8194413a0b58e34b76d2ceaed47fd2/cycle23/track-p/s30)
- **固定回帰。** オーナーの7負2正をそのまま追加。通常・本体先・要約先で7拒否と記名出力保全。二正例の42 nativeに正常と確保失敗を含む。要約先の直和値移転・確保失敗時の旧値・外部のspanを72 nativeで照合。貸出しのowner sumとCへのowner carrierは基線どおり拒否。compilerの1,124箇所の確保失敗とflush/close/commitで既存出力を保全し回復。
- **ビルド。** GCC14.2 Releaseの通常CLIは `8feda6e772132a096b5f5fda02eecb032c7d3d77bacf2ba3a495a6a9fe723471`。追跡CLIは既存3,000行の差0、指定9行追加。Clang23.1.3 ASan frontendの重点3/3およびV07/G07 CHECK/C17成功。
- **手元全件。** 同じ固定候補を GCC14.2 Debug＋LLVM23.1.3 で検証し、全1,473登録が通過。06:13:20–07:03:01 UTC、終了コード0、2,981.06秒。通常CLI SHA-256は `a397eced27baa3453d7b438542570276fb25c960733ac129707577e910091813`。`p2596_ways` 45.63秒、`p2596_exchange` 3.08秒。Release関連13登録も通過。生ログ `/workspace/scratch/cycle23-p-evidence/full-ctest.log`。新しいHTTPS cloneで89ファイルを照合し、復元した生ログと登録一覧から1,473行の結果を再構成した。 [固定Evidence](https://github.com/wakairo/NewLang_Evidence/tree/33ca66b72a847d2ba5f08f1f51b35addac20ef42/cycle23/track-p)

## いまの状態（第22回、2026-12-29 JST）

基点は Compiler main `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79`。Pank Minus 0.7 と採用済み errata を適用する。共有 checkout は保全し、P の作業は `/workspace/scratch/cycle22-p` と専用 worktree にある。 [#2596 RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8171064695) [#2557 RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8171065580)

- **#2596 の局所修復は採用保留。** `ae11dbd8bae921520636bba8f2c1050179b24b38`（tree `466dc534b4581a552cddde5d46780bd53fa0d5e0`、`cycle22-p-constant`）は整数の一点区間を要約結果に保持する。狭い版 `fd94401f3feed042685b9ecf39f78e328545baa8`（tree `4c6893401855e59c2d0ca1a2e23e36cca858d8e1`、`cycle22-p-evaluated`）は評価済み比較だけに使う。G07 原本では本体展開 1,116→525、保持値 3,790→3,597。B19 は `FIELD-STALE-BASE`。V07 原本は両版で `P3-RESOURCE-LIMIT`。交互3対の中央値で、広い版は C の基線 11.094→18.470 user CPU秒、狭い版は P の基線 10.833→17.262 秒。狭い版の最大 RSS は 1,443,320→1,515,848 KiB。 [C の性能裁定](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8171846729)
- **V07 を標準上限で受理する仕事は残る。** 上限を一時的に 8,192 にした原因測定は、原本の CHECK、通常 C17、strict GCC native まで成功し、完了には 5,142 の保持値が必要だった。標準予算での #2595 分離試作では 251 分離のうち 211 回が既存応答で移送できたが、両分離試行と通常最終 CHECK は値の上限で停止。既存応答は Domain/region 数の継続と、実際の保存場所の変更を説明できる時に限る。所有配列の交換を単純な `EFFECT_CHANGE` へ拡張しなかった。
- **位置付き再検査の試作。** 実際の `SUMMARY-PREMISE` 失敗の source・span・callee を記録し、定義試行を戻してその位置だけ元本体で再検査。実引数が同じ保存場所を指す `exchange` だけを開き、先行の無関係な `write_at` は要約を使用した。小例の CHECK、C17、native は成功。V07 は限界が残る。後続の数値境界には、どの呼出しが事実を供給するかを示す別の根拠が要る。
- **#2557。** `.len` の条件付き説明と自動修正抑止は `d704153c30b86a4a88cff1ead24ac710b224a484`（tree `b5c0db4cae71407b0c6782472b6953b89ac8b356`）。同じ `SOURCE-DOT-RESERVED` と位置で、フィールドは `value@len`、借りた span 長は `len(span)`。関連4登録と76観測、strict GCC/Clang native 16成功。C が #2626 を main `7fcdefc393f3ddc76bc125aaade49e68fec38e52` に採用。別単位の局所 `ptr` は `c222b1a9a62d7f00013fcd9ea4a7540673b68c24` の独立記録を参照。S30 原本は `USIZE-ADDITION-PRECISION`。外の持ち主を反復ごとに借りる伸長対照の成功・2失敗経路は48観測済み。 [診断 #2626](https://github.com/wakairo/NewLang_Compiler/pull/2626) [局所 ptr の報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8172341356)
- **要約候補の全件。** `ae11dbd8` GCC14.2 Debug＋LLVM23.1.3。通常全1,473登録は 02:24:34 UTC 起動、03:26:07 UTC 完了、1,472成功・`p2596_ways.integration` の90.12秒 Timeout 1件（3,692.81秒、CTest exit8）。別の T991 合成2件は同一コンパイラで2/2。#2626 採用後の main の走行とは区別する。
- **ways の別走行。** 全件終了後に同構成の基点 `fb131b48` と `ae11dbd8` で同じ試験を順に実行し、両 exit0。96小例チェック中72受理、追跡2,926件について各版内の入口一致を確認。基点→候補で wall 105.201→114.797 秒、user CPU 72.133→70.642 秒。両版とも登録の90秒を越えた。原走行の Timeout を保持。
- **証拠。** 生ログ、登録一覧、別実行、原本と性能の表を固定。別HTTPS cloneで176件、766,910 bytes を復元し、元の全件ログとバイト一致を確認した。P 所有の重複ビルド中間物を整理し、固定バイナリと活動中のSDKは保持。 [固定 Evidence](https://github.com/wakairo/NewLang_Evidence/tree/1ed0c99535aa74d3e32c6e4c6fc481c8ed48c6b6/cycle22/track-p)
- **候補履歴の保存追補。** 公開基点 `fb131b48` 以降の採用保留版 `ae11dbd8` と `fd94401` の4コミットを 3,544 bytes の Git bundle に収録。新規の HTTPS クローンで元のコミット、ツリー、親を照合した。標準上限4,096の呼び出し位置別再検査試作と計装版は個別の差分を復元し、それぞれのツリーを確認した。 [保存物](https://github.com/wakairo/NewLang_Evidence/tree/fa966b019fa188439c0e12afea49ba30f5025146/cycle22/track-p/preservation) [復元記録](https://github.com/wakairo/NewLang_Evidence/blob/fa966b019fa188439c0e12afea49ba30f5025146/cycle22/track-p/preservation/restore-receipt.txt)

## 前回の引き継ぎ（2026-12-29 JST、第21回の締めの後。開発主体の移動の引き継ぎ）

**まずここだけ読めば始められます。** 続きは、担当する区分の節（#2567 重い関数、#2596 要約、#2557 適合）だけで足ります。その下は各回の記録で、新しい順です。独立Rはこのメモを読みません。

- **基点**: Compiler main `fb131b48afbc9c6a2be9b7e0b4d6024c307fbc79`。必須CIと、ASanを含む全件の検証は全部成功。Pの未採用の候補は、下の draft PR 2595 だけです。
- **次の指示はまだありません。** 第21回は締め、第22回の開始はオーナーの指示待ちです。先に[Cの締めと第22回の提案](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8168662629)を読んでください。提案の主は、弱いモデルがPankで書けない理由を直すことと、足りない事実に関係する呼出しだけを開くことです。

### 検査は今、どう進むか（`src/semantic_check.c`）

1. 定義を、呼び先の**要約**で検査する。普通の探し方、だめなら広い探し方（#2596、PR 2606、2620、2623）。
2. 要約で決まらない定義は、**本体を開いて**検査する。普通の探し方（呼出しの答えを使い回す）、広い探し方（数の関係を多く探す）、答えを使わず全部を開く検査、の順（#2590、PR 2593、2619）。広い探し方を使った後にどれかの定義で断ると、全部の定義を最初から見直す。断る重い物が遅い主な理由。
3. 値の表は4,096個。1つの入口から検査する全部の関数で分け合う（#2567）。

### Pの仕事の区分と、残り

| 区分 | issue | 残り |
| --- | --- | --- |
| 関数の要約 | #2596 | 要約で決まらない定義が1つあると、下の本体を全部開き、呼ぶ側も続く。[Rの重い3本の原因](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8168661429)。値を返すだけの関数を `\|\|` の右で呼ぶと範囲が残らない小さい欠陥も、同じ所にある |
| 重い関数、時間とメモリ | #2567 | 下の「#2567 重い関数」の節 |
| 数の関係 | #2590 | 下の #2590 と #2613 の節 |
| 適合 | #2557 | 元のS30、持ち主の入った `struct` の組み直し、§18.1c、局所の `ptr` への `loan_write` |
| 診断 | #2611、#2621 | 注意が来ることのある条件を指す。上限で終わった検査が「確かな誤り」と言う |

### どの変更にも効く決まり（第18〜21回で、破るたびに失敗した物）

1. **「公開の集合で差0」を、失わない証拠にしない。** 第21回の PR 2619 だけで、差0のまま通る物を失う形が2つ見つかった。変えた仕組みが頼る前提を文にし、その前提を破る小さい例を総当たりする。
2. **受理は、`--check` とCの生成の両方で比べる。** 片方だけでは、検査は通るのにCにならない物を見落とす。
3. **別々に正しい2つの変更も、合わせた版で審査する。** PR 2620 と PR 2622 は、合わせると誤受理になった。
4. **完成品だけでなく、書いている途中の版の時間も測る。** 断る時の時間と最大メモリも、採否の線に入れる。
5. **上限は、当たる物を狙って探してから決める。** 公開の集合には、上限の近くの物がほとんど無い。
6. **`src` を変えたら、全targetを組み、全CTestを流してからpushする。** ASanとUBSanで組んだコンパイラでも流す。
7. 応急の直しを急がない（オーナーの方針）。原因と直し方が分かるまでは、mainの穴が開いたままでもよい。

## #2567 重い関数、検査の時間とメモリ（第18〜21回。最後は main `bb369774` に採用）

第21回は [PR 2619](https://github.com/wakairo/NewLang_Compiler/pull/2619)。道具は Evidence の branch `claude/project-thread-31rtar` の `p21-heavy/`（READMEが入口）。原因の表は [#2567](https://github.com/wakairo/NewLang_Compiler/issues/2567#issuecomment-8151557196)。

**原因**: 数の証明が1度届かないと、答えの使い回しを止めて、呼び先を全部、2回開き直していた。安い広い探し方は最後だった。
**直し**: 広い探し方を、小さい持ち分で先に試す（`check_definition_soon`）。外れたら、試しの答えを消し（`answers_undo`）、前と同じ順へ戻る。開き直さないのは、来ない腕の中でも断る持ち主の誤り4種類だけ（`bodies_may_tell`）。

| 題材（`--check` の秒） | 前 `8d58c902` | PR 2619 | 最後のmain `fb131b48`（Tの環境） |
| --- | ---: | ---: | ---: |
| L1（通る） | 20.5 | 14.2 | 2.3 |
| L01（通る） | 23.3 | 17.1 | 8.6 |
| B35（断る） | 19.4 | 7.7 | 9.1 |
| B16（断る） | 6.1 | 2.9 | 3.6 |

前の2列はPの環境なので、最後の列とは比だけを見る。L1とL01の残りは、PR 2623（要約のまま広く探す）が縮めた。

1. **使い回しの答えは、数の関係を落とす。だから「確かな数の誤り」は確かではない。** 関係を知ると来ない腕の中なら、正しいプログラムである。Fが見つけた。
2. **仕事の上限（`proof_limit`）は、問いと問いの間でしか見ない。** 1つの問いが、400万の上限を5,300万まで超えた。問いの途中で止めるのは `proof_room`。
3. **外れた試しは、何も残さない。** 残した答えが後の検査を変え、合否が偶然で決まっていた。
4. **最後の探し方の持ち分は、前に使った仕事で決まる。** 検査の回数を減らすと持ち分も減り、上限の近くの物を失う。`tests/p2567/order.py` の最後の1本が守る。この1本は、関数の名前（検査の順）を変えると気付けなくなる。
5. **捨てた案**: 断られた証明が読んだ値を作った呼出しだけを開き直す。呼び先が `bool` や種類を返して道が決まる形を失い、拾うように広げると遅くなった（`dropped-traced.patch`）。第22回の「関係する呼出しだけを開く」は、この失敗から始めるとよい。
6. **印を外しても試験が気付かない所が3つある**（`may_part` の注）。変える時は、Fの `f2619/partfuzz.py`（branch `claude/project-thread-rtu8lt`）を流す。
7. 時間は、ほかの仕事を止めて1本ずつ測る。同時に流すと、15秒の物が24秒に見えた。

**残り**

- 断るB35は、検査だけで1,217 MB。目標の1,024 MBに届かない。
- 値4,096個の上限で、普通の変更（Rの V07）が通らない。上限を上げるのでなく、関数ごとに分けるのが筋と見ている。試作は draft [PR 2595](https://github.com/wakairo/NewLang_Compiler/pull/2595)（未審査、基点が古い。`book` の例で1,046 → 522 MB）。使うか閉じるかは、要約の次の形を決めてからCが判断する。
- `mixed-250-1-middle` は、試しが外れる分だけ約1.4倍遅い（0.98 → 1.37秒）。
- モデルの途中の版に、断るまで30秒を超える物が3本ある（最長45秒、Tの測定）。
- 答えの鍵の項目と条件50のうち29は、外しても試験が気付かない（[第18回](https://github.com/wakairo/NewLang_Compiler/issues/2567#issuecomment-8121376725)）。

**環境を作り直す時**

- 題材: L1、B35 は Evidence の branch `archive/cycle20-r-originals`（`good/L1_inventory.nl`、`bad/B35_L1_inventory.nl`）、L01、N32 は `archive/cycle19-r-originals`（`pos/`、`neg/`）、B16、S30 は `archive/cycle18-r-originals`（`bad/`、`good/`）。
- 公開の集合: Evidence の branch `track-t-memo` の `archive/cycle*/*public.jsonl`。1行に1本、`source` に原文。`orc.py` と `emit.py` の中のパスは、前の作業環境のままなので直す。
- 組み立て: `cmake -G Ninja -DNEWLANG_FRONTEND_ONLY=ON -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc-14`。CTestは `gcc` と `cc` を gcc-14 へ向けて流す（4コアで約13分）。作業環境のせいで落ちるのは `p1544_native` と `p694_named_output` の2件。同じフォルダで2回流す時は、残った `p11*-native`、`p1203-native`、`p1208*` のフォルダを先に消す。残っていると、また落ちる。

## #2596 関数の要約（第20〜21回、2026-12-29 JST。main `fb131b48` に採用済み）

「呼ぶ側は、呼ばれる関数の本体を開かず、要約だけで検査する」仕組み。合否を決める本番の仕組みになった。[第21回の締め](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8168662629) 。未pushの変更と、開いたPRは無い。

**入った順**

| 段 | PR | 何をするか |
| --- | --- | --- |
| 段A | [2602](https://github.com/wakairo/NewLang_Compiler/pull/2602) | `--audit-summaries`。要約と、本体を開く検査を比べるだけ |
| 段C | [2606](https://github.com/wakairo/NewLang_Compiler/pull/2606) | 定義の検査を、要約で決める |
| 統合版 | [2620](https://github.com/wakairo/NewLang_Compiler/pull/2620) | 入口も要約で済ませ、定義の証拠からCを書く |
| 広い探し方 | [2623](https://github.com/wakairo/NewLang_Compiler/pull/2623) | 本体を開く前に、要約のまま広い探し方を1回試す。検査とCの生成の食い違いも直した |

**コードの入口**

- `src/function_summary_internal.h`：要約の中身、効果、監査の比べ。
- `src/semantic_check.c` の `decide_by_summaries`（呼ばれる側から順に定義を決める）、`decide_definition`（1つの定義で、要約＋普通、要約＋広い、本体＋普通の順に試す）、`try_definition`（1回の試し）。上限は `TOLD_WORK`（100万）。
- `src/main.c` の `compile_told`（要約の道で入口を検査し、Cを書く）と、`compile_v0_reading`（2つの道の順）。どちらの道を先にするかは、`src/c17_export_internal.h` の `export_walks_again`（`WALKS_AGAIN`、1,000節）。
- 道を固定する組み立て：`-DNEWLANG_SUMMARY_ENTRIES=never|needed|always`。小さい例は、`always` でないと要約の入口を通らない。
- 試験：`tests/p2596/`。`audit_inputs.py`（全部の `.nl` で要約と本体を比べる）、`effects.py`、`told.py`、`entries.py`、`ways.py`（3つの入口の合否が同じか）。

**守る決まり**

1. **要約の間違いは、そのまま誤受理になる。** 後で止める網は無い。要約を変えたら、`audit_inputs.py` と、Fの手書きの組を必ず流す。
2. **どちらかの道で通れば受理する。** 大きさの境は、先に試す道だけを決める。境で合否を決めた試作は、同じプログラムを、大きければ通し、小さければ断った。
3. **2つの道に、別々の文脈を渡す。** 検査は断る時も文脈を書き換える。同じ文脈を使い回した PR 2620 は、`--check` が通す物を `--emit-c-library` で断った。
4. **受理は、`--check` とCの生成の両方で比べる。** 上の欠陥は、`--check` だけで比べたので見落とした。
5. **上限は、試す探し方の全部に掛ける。** 片方だけに掛けた試作は、上限の少し外の関数で、mainの2倍以上遅くなった。
6. **守りを「試験が気付かない」という理由で外さない。** 理由は PR 2620 の [issuecomment-8159105506](https://github.com/wakairo/NewLang_Compiler/pull/2620#issuecomment-8159105506) 。
7. **単独で正しい変更も、合わせた版で審査する。** PR 2620 と PR 2622 は、合わせると誤受理が出た。
8. 新しい `.nl` を足したら、`python3 ci/minimum/corpus.py BIN` を手元で流す（数秒）。`corpus.tsv` はオプション無しの結果で、`--check` の結果ではない。PR 2623 では、これを怠って必須CIを赤にした。
9. 時間は、2つの版を交互に流して比べる。同じ版のL01が、同じ環境でも8.5秒から10.7秒まで動いた。

**独立Rの重い3本（G07、V07、B19）に得が届かない理由**

Cが調べた結果は [#2596 のコメント](https://github.com/wakairo/NewLang_Compiler/issues/2596#issuecomment-8168661429) 。Pはまだ再現していない。

- 要約で決まらない定義が1つあると、その下の本体を全部開く。呼ぶ側も続けて決まらなくなり、`main` でまた全部を開く。G07では、検査の時間のほとんどが、最後の `main` の1回だった。
- 小さい原因：定数を返すだけの関数を `||` の右で呼ぶと、要約だけでは範囲が残らない。先に `let` で受ければ通る。これだけを直しても、G07は 918 MB（元は 1,287 MB）で、V07は変わらない。
- V07は、`main` が値4,096個の上限で止まる。要約とは別の上限。

**次の仕事（順はCの提案。開始はオーナーの指示待ち）**

1. **足りない事実に関係する呼出しだけ、本体を開く。** 今の `by_bodies` は、定義ごとに全部か無しか。Rの3本、B35、B16に効く見込みだが、確かめていない。
2. **要約の道で、関数が本当の誤りで断られたら、最初からの検査へ戻らずに答える。** 今は、広い探し方の印が1つでも付くと、全部を捨ててやり直す。B35は、要約の道で誤りに着くまでが約2秒、やり直しが約7秒。B35とB16が、PR 2619 だけの時より1.36倍と1.33倍遅いのも、この無駄のため。最初の診断が変わらないことを、公開の全件で確かめるのが条件になる。
3. 定数を返す関数の、小さい欠陥（上）。
4. `ways.py` は、「要約の道が先で、その文脈を本体の道へ渡す」変更に気付かない（[Fの指摘](https://github.com/wakairo/NewLang_Compiler/pull/2623) ）。害の出る例はまだ無い。
5. 来ない腕の注意の残り（#2611）と、上限で終わった検査が「確かな誤り」と言う件（#2621）。
6. 上限100万は、L01を見て決めた数。必要な最大は約69万だった。知らない題材で決め直す余地がある。

**道具**（Evidence の branch `claude/project-thread-e26tky`。どれも README が入口）

- `cycle20_summary/`：段Aと段Cの比べ、効果の乱数、壊した版。
- `cycle21_stage_c/`：要約の数を数える差分。`counts-fb131b48.patch` は今のmainに当たる。段Cの数は、`counts-stage-c.patch` を `456acfdc` に当てて測る。
- `cycle21_unified/`：統合版の比べと、Fが入れた欠陥の一覧。
- `cycle22_wide_summary/`：広い探し方の実験、46,398本の1本ごとの結果、検査とCの合否を比べる `ceall.py`。

## #2557 適合の未達、再帰、`unchecked`（第18〜21回、2026-12-29 JST。main `fb131b48`）

mainに入った物は、再帰（A17）の [PR 2592](https://github.com/wakairo/NewLang_Compiler/pull/2592)、[2600](https://github.com/wakairo/NewLang_Compiler/pull/2600)、[2603](https://github.com/wakairo/NewLang_Compiler/pull/2603) と、第21回の [PR 2618](https://github.com/wakairo/NewLang_Compiler/pull/2618)（借りた payload の欄、 `bool` と `byte` の貸出し、くり返しで持ち主を終えて `return` ）、[2622](https://github.com/wakairo/NewLang_Compiler/pull/2622)（関数の中の `unchecked ref_from_ptr` 、DI-065）、[2624](https://github.com/wakairo/NewLang_Compiler/pull/2624)（固定Arrayの丸ごとの読み書き、受け取った持ち主をくり返しから返す形、合流で残す事実）。途中のPR、未pushの変更は無い。[締めの報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8165907347)

**残り（まだ断る、正しい形）**

1. **持ち主の入った `struct` を組み直して `continue` で渡す形と、§18.1c。** どちらも「持ち主がある時とない時で責任が変わる」ことを、世界の比べに入れる仕事。別々に足さず、1つの設計で決めるのを勧める。§18.1cだけで600〜1,000行の見積もり（[理由](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8156102737) ）。前の方は、外に置いて `loan_write` で欄を変える書き方なら今も通る。
2. **第18回の原本S30。** 通す試作は、失う受理2、時間とメモリの線を超える物32と6で外した。証明の探し方（#2567）と一緒に直す。
3. **再帰**：持ち主を値で渡す形（A17の下限の外）、 `Option<span>` の引数、 `ptr` を渡す形。 `ptr` を通す前に、再帰の中だけ配列の要素の `ref` から `ptr_from_ref` が通る点を先に直す（[理由](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8139146211) ）。
4. 局所の `ptr` への `loan_write` 。

**次に触る人への注意**

1. **単独で正しいPRも、先に入る物と合わせて流す。** PR 2620 と 2622 は、合わせた時だけ誤受理が1つ出た（Fが発見）。作者が引き受けた `ref` の先は、どの場所とも重なりうる。要約の「重ならない」の問い（ `lent_meet` ）で別物とみなさない。
2. **頼った約束の記録は、入口から検査をたどって作らない。** 要約、再帰、前の答えで進む呼出しが抜ける。定義の検査が残した約束を、プログラムの文面でたどる（ `note_promise` 、 `copy_call_complete_promises` ）。記録は生成Cの先頭のコメントに出る。
3. **試験が守っていない条件が4つある。** `passed_owner` ／ `passes_owner` の3つと、 `join_copy_sum` に渡す `parted` 。外しても試験は落ちないが、守りなので消さない。
4. 要約に関わる変更は、 `-DNEWLANG_SUMMARY_ENTRIES=never` と `always` の両方で組み立てて比べる。今の境では、小さい試験は新しい道を通らない。書ける場所を増やしたら `tests/p2557/after_calls.py` に悪い例を足す。
5. 受理は `--check` とCの生成の両方で比べる。食い違いは18,995本中530本で、今回の変更の前と同じ。
6. 断りの選び方を変えたのは、 `unchecked` を使うプログラムだけ。全部に広げると、悪くなる診断がある。
7. 手元で `rollback|_oom` とASanの試験を外すと、CIで初めて落ちる。 `ci/minimum/corpus.tsv` は、出す版のコンパイラで作り直して比べる。
8. 再帰の深さは、段数でなく、使ったスタックの大きさで止める。上限を渡す呼出しは4か所あり、渡し損ねると黙って効かなくなる。止まることを見る試験は `-O0` で組む。

道具と試作は [`p2557_recursion/`](https://github.com/wakairo/NewLang_Evidence/tree/claude/project-thread-rlupfl/p2557_recursion) （再帰の詳しい残りは `MEMO.md` 、第21回は `cycle21/README.md` 、S30の試作は `cycle21/s30/` ）。branchは `claude/project-thread-rlupfl` 。

## 数の関係、普通のプログラムの到達、断る時のメモリ（第18〜21回のまとめ、2026-12-29 JST。引き継ぎの入口）

**このスレッドの直しは全部mainに入っていて、開いているPRも、未pushの物もありません。** 詳しい経過は、下の #2613、#2609、#2590、第18回の節にある。道具は Evidence の branch `claude/project-thread-90ny58`（`p2590/` と `p2557/`）。

**今の形**：関数ごとに、まず普通の探し方、数の関係の不足で断った時だけ広い探し方（`wide`）を使う。第21回の終わりには、広い探し方も要約で始まる（上の #2567 と #2596 の節）。証明の問いは `src/integer_guard.c` の `linear_proved` が1つの入口で、道具は `src/linear_facts.c`。守りの上限は、関数の仕事と、1つの問いの事実400万個の2つ。

**最後のmain `fb131b48` で測り直した残り**（[表と例](https://github.com/wakairo/NewLang_Evidence/tree/claude/project-thread-90ny58/p2590/handoff) 。`--check` だけで、Cの生成は流していない）

1. **確保した配列に書いた数を読み戻すと、範囲が分からなくなる。** 機能を3つまで組み合わせた正しい3,724本のうち、断られるのは763本で、その708本がこの形（`o2-C-right.nl`）。仕様の違反とは限らないが、1つの原因で一番多く動く。
2. 第18回の原本 `S30` は、まだ断られる（72行の `fields + usize(1)`）。関係の無い呼出しを1つ外すと通るので、受理が呼出しの数に左右されている。
3. 引く数と割る数が同じ形（52本、`j2-d2-C-right.nl`）と、合流、くり返し、割り算か腕を重ねた3本。
4. 入れ子のくり返しの遅い例：`slow/72-2909.nl` は通るまで12秒。
5. 直った物：#2613 の35行の例と、「語が4つからは断る」安全な数え上げは、要約の後に通るようになった。前に残りと書いた `72-1102`、`9173-138`、`S30-small` も通る。

**次に直す時の決まり**

- 遅さや大きさは、推測せずに数えてから直す。推測は3回外れた。
- 失わないことは、測るだけでなく仕組みで守る。順番や上限を変えると、毎回別の1本を失った。
- 上限を決める前に、上限に当たって通る物を狙って探す。使ったことの無い乱数の種を毎回足す（使用済み：72〜74、76、78〜88、101、9173）。
- 断る物の時間と最大メモリも見る。
- pushの前に、全部の試験を最後まで流す。

## #2613 断る時のメモリ（第21回、2026-12-29 JST。main `32733c6c` に採用）

[PR 2617](https://github.com/wakairo/NewLang_Compiler/pull/2617)。35行のプログラムを断るのに3.9 GBを使っていた。広い探し方の1つの問いが、同じ事実を236万個写していた。中身を1つだけ持ち、1つの問いの事実を400万個までにして、127 MBになった。

1. **採否の線に、断る時の最大メモリも入れる。** 時間だけを見ていたので、PR 2593 で気づけなかった。
2. **上限は、手元の最大に余裕を掛けて決めない。** 「通る物の最大の47倍」にした最初の上限は、狙って探すと、通る物を1本失った。上限に当たる通る物を探す道具（`p2590/memory/hunt.py`）を、上限を決める前に使う。
3. 残り：断る時間（モデルの途中の75版で合計401秒、第20回の前は26秒。#2567）。語が4つから安全な数え上げを断る件は、最後のmain `fb131b48` では通るようになった（原因は調べていない）。

## #2609 使い回した答えを、本体につなごうとした誤り（第20回、2026-12-28。main `b82b021c` に採用）

[PR 2610](https://github.com/wakairo/NewLang_Compiler/pull/2610)。`usize` 2つの関数の1つ目の引数が、答えを使い回した呼出しの時、無い本体をつなごうとして内部の誤りになっていた。

1. **内部の誤りは、答えを使わない検査し直しに隠れる。** 小さいプログラムは通るので気づけず、大きいプログラムだけが断られる。`call_resolved` などの内部の誤りを出す所に印を足し、公開の全件で数えると見つかる。
2. **古い専用の経路の試験は、この隠れたやり直しに頼っていることがある。** `p1615` の4件は、同じ数を渡す呼出しを含む題材だったので落ちた。別の数を渡す題材に替えた（Cが認めた）。
3. **`src` を1行変えただけでも、全部の試験が終わる前にpushすると、必須CIを赤にする。** 今回も `82a1bbff` で起きた。

## #2590 数の関係を2段の検査で入れる（第20回、2026-12-28）

[PR 2593](https://github.com/wakairo/NewLang_Compiler/pull/2593) は main `e8790170` に、続きの [PR 2608](https://github.com/wakairo/NewLang_Compiler/pull/2608)（長い関数の仕事を減らす）は main `3b7eb0c3` に採用済み。道具は Evidence の branch `claude/project-thread-90ny58` の `p2590/`。

1. **失わないことは、測って守るのでなく、仕組みで守る。** mainの探し方を先に使い、断った時だけ広い探し方で最初から検査する。第19回に3回続いた「直すと別の1本を失う」が、使っていない乱数9,300本でも0になった。
2. **遅い時は、関数ごとの時間と診断を出してから直す。** 上限の引き継ぎという推測は外れで、小さい関数の読み直しを腕の回数に数えていたのが原因だった。
3. **main自身が同じ失敗を何度もやり直す。** 2回目の検査がそれを引き継ぐと、断る時間が2倍を超える。2回目は1回だけにして、失う物は0だった。
4. **「値が分からない」つもりの古い試験を疑う。** 定数から値が分かる題材が4本あった。
5. **同じ問いを何度もしている所は、上限でなく仕事を減らす。** 長い関数の仕事の約9割は、似た事実についての「証明が無い」という答えだった。無いことを示す値の例を16個覚えて先に当てると、500行の関数の仕事が1,410万から280万に減った（PR 2608）。原因は、boolの道の数という推測とは違った。
6. 残り：第18回の `S30`（仕事が2,200万、上限は400万。前の条件を読み直す回数を減らす）、三つ組の `a1-l1-d1`、`j2-l2-a2`、`j2-l2-d1`、能力を混ぜた乱数の断る時間（PR 2593の前の約2.2倍）、`L01` の遅さ（1回目の検査の状態の写しで、別の原因）。

## #2590 くり返しと関数の間の数の関係（第19回、2026-12-28 JST。第19回では不採用。続きは上の節）

候補は Compiler の [PR 2593](https://github.com/wakairo/NewLang_Compiler/pull/2593) の `138c6f5c`（main `64ecc574` と合流済み、draft）。誤受理は全部の集合で0。初めて使う乱数74で正しい物を2本失い、先に決めた線（1本まで）に届かなかった。道具と残る例は Evidence の branch `claude/project-thread-90ny58` の `p2590/`。

1. **第20回は、失わないことを仕組みで保つ形から始める。** mainの探し方を先に試すか、断った時だけmainの探し方で見直す。順番や上限を直すと、そのたびに別の1本を失った。
2. **測る時は、使ったことの無い種を毎回足す。** 同じ種だけだと、失う物に気づかない。
3. **時間は、並べた数と入れ子の深さでも測る。** 数えるくり返し40個（Fの `grow.py`）と三重のくり返しで、公開の集合では見えない遅さが出た。
4. **全部の試験を最後まで流してからpushする。** 途中で出した `3f283734` は、必須CIの `p2557_ordinary` で落ちた。
5. 残り：失う `72-1102` と `9173-138`（どちらも断る所には実際には来ない）、Tが持つ乱数74の2本（中身は未公開）、断るまでが0.7秒から29秒に延びた `9173-3833`、呼出しが多すぎる時の関数の結果と引数の関係。

## 第18回の統合（2026-12-27。main `73012644` に採用）

候補は Compiler の [PR 2588](https://github.com/wakairo/NewLang_Compiler/pull/2588) の `c7f100ce`。1本目の [PR 2587](https://github.com/wakairo/NewLang_Compiler/pull/2587) を丸ごと含むので、2587 は閉じた。道具は Evidence の branch `claude/project-thread-e26tky` の `cycle18_int/`。

必須CIを3回落とした。どれもpushの前に手元で分かる物だった。

1. **`newlangc` だけでなく、`BUILD_TESTING=ON` の全targetを組み立てる。** 試験が `src` を直接取り込むので、一部のtargetだけに渡した定義は届かない。
2. **試験を消したら、名前を `.github` と `ci/minimum` でも探す。** 前の回のメモ（下の #2476 の4）にもあったが、見落とした。必須の一覧を変えるのはCの裁定が要る。
3. **UBSanの組み立てでも試験を流す。** 空の鍵の `memcmp` と、構造体の中の配列の範囲外は、ReleaseとASanでは見えなかった。関数の番号は、初めから登録してある関数も数えるので、宣言の数の上限では足りない。
4. **`src` の文を変えたら、その文を探してわざと壊す試験も直す**（`tests/p2545/run.py`）。
5. 残り：`linear_join` の速さの直し（[案と数](https://github.com/wakairo/NewLang_Compiler/pull/2587#issuecomment-8121572697) ）。`break-first` が約2.3秒から約0.9秒になり、判定の違いは0。

## #2557 普通のプログラムが通る割合を上げる（第18回の準備、2026-12-27。第18回の統合でmainに入った）

Compiler の branch `claude/project-thread-90ny58`。`6a94bd64` は、くり返しの入れ子、直和の配列、`==` で終わる数え上げ。`fd630ca3` は、その上に `HeapArray` の入替え（errata A10）。[A10の報告](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8120174319) 、道具は Evidence の同じ名前のbranchの `p2557/third/`。

1. **「変わらない」を前提にした所は、変える操作を足す時に全部探す。** `HeapArray` の長さは場所にある間は変わらないとして、合流の後も元の長さを残す関数があった。A10を足すだけだと、短い配列に替えた後も前の長さを信じる。
2. **守りは、外した版を乱数が見つけるかで確かめる。** 最初の乱数は、借りた範囲を後で使う形が少なく、守りを外しても1,500本で1本しか見つけなかった。使う形を増やした `exfuzz2.py` では1,000本で9本。
3. **CHECKとC17の出力は、同じ判定を別々に計算する。** 片方だけ広げると、CHECKは通りCにならない。
4. 残り：2つの場所から選んだ `ref` 越しの入替え、検査の時間（273行の `json` が4.5秒、`sheet` は上限で断る）、#2567 の答えの使い回しと合わせた時の確認。

## #2476 旧いC17経路（`LiveTail`）の撤去（第17回、2026-12-27。main `9f7aa67a` に採用）

候補は Compiler の [PR 2575](https://github.com/wakairo/NewLang_Compiler/pull/2575) の `176b7823`（統合版1の `a5229d62` の上の3つのcommit）。[報告](https://github.com/wakairo/NewLang_Compiler/issues/2476#issuecomment-8112748615) 、道具は Evidence の branch `claude/project-thread-e26tky` の `p2476_cycle17/`。戻す時の条件は台帳 DI-042。

1. **出力を消す時は、判定だけでなく生成Cの文字も比べる。** 前の回は判定だけを比べ、「変わるのは `LiveTail` だけ」と言い過ぎた。63本の生成Cが変わっていた。
2. **合格した試験が、まだ何かを確かめているかを見る。** 出力器の観測用マクロに頼る試験は、マクロが消えると黙って合格する（`p1426_cli_native`）。登録された試験が `#define` する名前を、compilerが出す名前と突き合わせる。
3. **`.nl` が通らない検査も、残す単体試験が使うことがある。** 消したら、`.nl` の比較の後に単体試験も流す。
4. **試験を消したら、`none`・`address`・`undefined` の3つで設定を通す。** 時間の設定やCIの表に、消した名前が残る（`cmake/ctest-timeout-budgets.cmake`、`ci/minimum/matrix.py`、`.github/`）。
5. 残り：一度も通らない関数の点検、前から登録されていない古い道具（`p1062` など）、専用の読み（1回目）をやめる時に止まる24本。

## #2557 適合の残り（第17回、2026-12-27 採用。守りの試験は PR 2581 で次のmerge）

1回目は Compiler の PR 2566 の `f7e6218` まで（統合版1は PR 2579 の `a5229d62`）。2回目は同じ PR の `98b17644` まで（main `9f7aa67`）。[まとめ](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8113122692) 、道具は Evidence の branch `claude/project-thread-90ny58` の `p2557/second/`。

1. **番号をほかのTrackへ渡すのは、全CTestの後にする。** 比較の差が0だったので待たずに `aa256ea` を渡し、必須CIが赤になった。`tests/p2476/specialized` は原本に1行足してから検査するので、`.nl` の比較に出ない。
2. **矛盾した事実は、全部を捨てずに、減らして聞き直す。** 比較1つで言える「0でない」が、相手の範囲との食い違いで消えていた。公開の集合には、この形が1本も無い。Tの `joins.py` が見つけた。
3. **値の番号を数える所は、型の一覧でなく `is_copy` で分ける。** 型の一覧で分けた版は、試験だけが使う型で後退した。
4. 残り：くり返しの変数の持ち主の組み直し、新しい `LifetimeDomain` への交代、2つの入替え、`HeapArray`、`unit` を運ぶ形。終わったポインタの `addr`。

## #2545 同じ証明の問いの答えを覚える（2026-12-26 採用）

Compiler の PR 2552（`813992ff`、基点 main `3ec29202`）を main `56c8f060` に採用。設計は #2545 issuecomment-8091856304、道具は Evidence の branch `claude/project-thread-90ny58` の `p2545/`。

1. **途中で打ち切った探索の「はい」は、真偽でなく回数で信じるかを決める。** `agreed` は、矛盾を探す途中で上限に達すると「はい」に倒れる。設計の文にはこの誤りがあり、FとBも別々に見つけた。
2. **古い答えを捨てる処理を書く代わりに、鍵を入力の全部にする。** 捨て忘れが起きる場所が無くなる。
3. 効き目は、覚える期間で決まる。1つの問いの中だけだと受理の合計は4%減。1回の検査の全体だと、遅い例で2〜3割減（次の回の候補）。
4. `check-format.sh` は、`git add` していない新しいファイルを見ない。足してから流す。

## 前の引き継ぎ（2026-12-24 UTC、記録）

基点は Compiler main `3205cd0e5c180273a7614c861b1bb5b40b6b82e8`。P の採用範囲と次の RELEASE は C の裁定を参照する。**独立 R はこのメモを読まない。** [main の採用記録](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8019063600)

- **#2470 を含む #2471** は main `8b52bf68` に採用済み。元の Domain と Allocation の通常関数での転送と明示 Return、確保結果の順序、元の Domain を持つ sum と借用 wildcard、同じ Domain 内の有限な read-only IF／値 MATCH が対象。 [C の採用範囲](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8015160670)
- **#2468 の最終候補 #2472** は `72a004b4eddba18a4d42a38ae726e4489d070d25`、tree `06df061226022df7b36ff8b3bebbe0dc88e089bb`。E1b は異なる型を順に確保する試行ごとの実型・サイズ・整列を、その試行を消費する MATCH に結び付ける。E4b は名前付き read 借用を payload の元の occurrence、親貸出、腕の scope に結び付け、元の Domain で実値と解放を確認した。消費する N4 は `P6-PAYLOAD-DISCARD`。 [実装 PR](https://github.com/wakairo/NewLang_Compiler/pull/2472) · [F の実行対照](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8018977337)
- **固定候補の検査** は GCC 14.2 Debug＋LLVM 23.1.3 の新しい全件走行で1,710/1,710（1,754.41秒）。追跡2,401/2,401は既存2,399同結果と追加2件、GCC／Clang O0/O2 の native・サニタイザ対照は328/328。独立原本15例も正例10/10、同値対5/5、目的診断5/5、誤受理0/5。実 main Full は必須8件・全16ジョブ成功。 [固定ログ](https://github.com/wakairo/NewLang_Evidence/tree/30117badfdc6a6a64717d03f2f5bf36ad252eceb/cycle7/track-p/2468-remaining) · [独立 R](https://github.com/wakairo/NewLang_Compiler/issues/2416#issuecomment-8018669262) · [実 main Full](https://github.com/wakairo/NewLang_Compiler/actions/runs/51500397361/attempts/1)
- **続く実装範囲は C の裁定待ち。** F が記録した未消費の確保結果の複数保持、名前付き Domain ref の別関数への受渡し、既知 Empty／Vacant などの対照には停止が残る。旧 C17 経路の撤去判断には35行の移行と既存実行・observer の照合が要る。 [F の適用範囲](https://github.com/wakairo/NewLang_Compiler/issues/2467#issuecomment-8018977337) · [旧経路の裁定](https://github.com/wakairo/NewLang_Compiler/issues/2469#issuecomment-8014912737)
- 停止時のログと完走時のログをそれぞれ保全。独立 clone でハッシュと1,710件の登録台帳の再生成を照合し、復元できる重複物を整理済み。引き継ぎ先では GitHub の固定証拠から必要なファイルを復元する。 [復元確認](https://github.com/wakairo/NewLang_Evidence/blob/cd3b404e704d15ec1347b552cd15a3e9b00b7003/cycle7/track-p/2468-remaining/archive-final-restored.log)

## #2476 第9回の前の調査（2026-12-24、判定待ち）

[結果](https://github.com/wakairo/NewLang_Compiler/issues/2476#issuecomment-8039225773)、試作と道具は [before-cycle9](https://github.com/wakairo/NewLang_Evidence/tree/59e913ecb33f2073a07621b8a06f4113ef347632/p2476/before-cycle9)。

1. **「合流で拒否される」ときは、表現が足りないと決める前に、出口ごとに分けるしくみの「違い」の条件を見る。** `p2199` の11件は、返す確保を違いに数えるだけで通った。
2. **失った検査の意味は、前と今の試験へ同じ故障を入れて比べると分かる。** 環境変数で故障を選べる版を1つ作れば、buildは1回で済む。
3. 普通の生成器は、解放のAllocationとStorageのregionを照合していない。CHECKだけが守っている。
4. `--check` が0で生成が3になるのは、旧い読みの断りが先に報告されるため。生成の未対応を数えるときは、終了コードだけで分けない。

## #2515 くり返しをまたぐ長さの証明（2026-12-25 採用）

候補は Compiler [#2522](https://github.com/wakairo/NewLang_Compiler/pull/2522) の `ba224ea3`（#2521 の `93776a1f` を含む統合版）で、main `fb4fdf46` に採用。[Cの記録と残件](https://github.com/wakairo/NewLang_Compiler/pull/2522#issuecomment-8078539985) 。[結果](https://github.com/wakairo/NewLang_Compiler/issues/2515#issuecomment-8068732553) 、道具は Evidence の branch `claude/project-thread-31rtar` の `p2515/`。

1. **位置を比べて除く代わりに、その時点の条件を持たせる。** 例外を2つ重ねた前の版は、置き場所を変えるたびに穴が出た。写しを持つ形では、例外が要らなくなった。
2. **「定義は通るのに呼出しで断られる」数も数える。** 自分の集合では0だったが、Fの例で4本、Tの新しい集合で9本出た。
3. **足すより、使う事実を減らして直せないかを先に見る。** 上の欠陥は、`break` の証明で呼出しだけの値を使わないようにして消えた。
4. 残り：loopの結果を次のloopへ渡す形、B06、`P14-CONTINUE-COPY` と `P14-CONTINUE-RANGE`（前からあるしくみ）が先に断る形、`break` で抜けた後の条件。

## #2514 CからPankを呼ぶ入口と、まとめて写す操作（2026-12-25 採用）

候補は Compiler [#2521](https://github.com/wakairo/NewLang_Compiler/pull/2521) の `93776a1f` で、main `fb4fdf46` に採用。[結果](https://github.com/wakairo/NewLang_Compiler/issues/2514#issuecomment-8068372249) 、道具は Evidence の [p2514](https://github.com/wakairo/NewLang_Evidence/tree/ddb2a1449e6988697f6c6152b9164b63289d2310/p2514) と `p2491_copy_elements/`。

1. **入口の検査では、呼出しを調べた後にcontextを変えない。** 封をした世界と食い違い、内部誤りになる。`called_from_c()` で避けている。
2. **使われない関数の型も、生成Cに定義が出る。** 型を足す時は、「使われない型 × 使われるコード」を総当たりする（`unused.py`）。
3. **確認を外した版を、自分の試験と他のTrackの集合の両方に流す。** 候補を出す前に、試験の穴が分かる。
4. 残り：生成Cの番号が動いて差分が大きい、先頭に足すヘッダーの指定、Cに出す名前の指定、1文字ずつ呼ぶ費用（[Track Vの指摘](https://github.com/wakairo/NewLang_Compiler/issues/2518#issuecomment-8068707299) ）。

## #2507 `HeapArray` の最小形（2026-12-25 採用）

候補は Compiler [#2511](https://github.com/wakairo/NewLang_Compiler/pull/2511) の `e77ffc07` で、main `4be6b586` に採用。[結果](https://github.com/wakairo/NewLang_Compiler/issues/2507#issuecomment-8063070384)、道具は Evidence の [p2507](https://github.com/wakairo/NewLang_Evidence/tree/502d30be2bb6b254a9b220d718b5926464cb888f/p2507)。残件はPRの本文とCのmerge記録。

1. **後で `replace` を足す時は、`keep_heap_lengths` と `edge_keeps` を先に見直す。** 場所に残る持ち主の長さは変わらない、という前提で動く。
2. **出口の検査は、名前の付いた値だけでなく、評価の途中の値も見る。** `f(b, return …)` の `b` の漏れは、自分の乱数でなくTrack Fが見つけた。mainの `OneBacking` にも同じ穴があった。
3. **速さを比べる長さは `volatile` から読む。** 定数だとGCCが判定を消し、2〜3倍の差が1.00に見えた。
4. **「使われない補助関数」と「結果の型が0」は、手元のGCCでは見えない。** draft PRを早く出し、CIのClangとsanitizerに見せる。

## #2506 fieldの直接読みと、確保を選ぶ関数の修復（2026-12-25 採用）

候補は Compiler [#2512](https://github.com/wakairo/NewLang_Compiler/pull/2512) の `83200cf7` で、main `c28d3087` に採用。loopの関係は第12回へ送り、作りかけは Evidence の branch `claude/project-thread-31rtar` の `p2515/`（#2515 で作り直した）。

1. **「CHECKは通りC17で止まる」数を、乱数で数える。** 誤受理0の乱数が見せなかった欠陥を2種類見つけた。
2. **事実の順番に左右される処理を足さない。** CHECKとC17の前の証明は、同じ事実を違う順番で並べる。矛盾する腕では、証明に使った事実だけを見る。
3. **原因を決めてから範囲を決める。** 食い違いはloopの関係のせいに見えたが、縮めて調べると、p2430の直しの側だった。
4. **世界を入れ替える処理を足したら、入れ替えをまたいで持つ写しを探す。** 構造体の写しでも、中のポインタは古い世界を指す。
5. **定義の負例は、関数を呼ばない `main` と組にする。**

## #2493 値どうしの関係を運ぶ（2026-12-25 採用）

誤受理の修正は Compiler [#2504](https://github.com/wakairo/NewLang_Compiler/pull/2504)（採用済み）。関係の候補は `005d043b` で、#2505 に合わせて採用済み。残りは、structの値を `w@field` で読む形（小さい見込み。[見積もり](https://github.com/wakairo/NewLang_Compiler/issues/2493#issuecomment-8056374851)）、参照の先のfield、配列の要素。[結果](https://github.com/wakairo/NewLang_Compiler/issues/2493#issuecomment-8055278593)、道具は Evidence の [p2493/relations](https://github.com/wakairo/NewLang_Evidence/tree/8b18647e856759e5a3efe53b7d0c13a1a4707973/p2493/relations)。

1. **事実には「どの道で本当か」を付ける。** 値の定義を全体の一覧へ入れると、通らなかった腕の事実で範囲外を読める。例外を足さず、道を引数に取る形にしたら、断っていた形も通った。
2. **壊した版が生き残ったら、試験の穴か、不要な守りかを、例を書いて決める。** `loop` の本体の守りは、乱数4種で誤受理0に見えたが、手で書いた1例で誤受理になった。その形に絞った乱数は、5,000本中422本を見つけた。
3. **統合する相手には、SHAだけでなく「新しい行が必ず通すべき関数」を伝える。**
4. **長い試験は、時間切れで切らない。** 切ると、残ったファイルで後の回が落ち、最初の回の合否の記録も消える。

## #2492 範囲の引数（2026-12-25 採用）

Compiler [#2505](https://github.com/wakairo/NewLang_Compiler/pull/2505) の `646175cd`（#2493 の関係の直しと合わせた1本）で、main `077e340f` に採用。[Cの最終判定](https://github.com/wakairo/NewLang_Compiler/issues/2492#issuecomment-8056330720) 、道具は [Evidence](https://github.com/wakairo/NewLang_Evidence/tree/32b67a477/p2492/span-param) 。

1. **呼出しごとの検査に、渡した長さを使わない。** 使うと、入らない枝の確認が事実と矛盾し、「矛盾からは何も言わない」規則で正しい関数が断られる。使うのは、どの配列かだけ。
2. **試験は、同じ関数を何度も呼ぶ形でも時間を測る。** 1回なら0.6秒、10回で2分16秒だった。原因は、検査済みの記録を問合せごとに全部調べ直すこと。
3. **並行する欠陥の例は、自分の新しい形に書き換えて流す。** #2504 の3つの漏れは、範囲の引数でも全部起きた。
4. **SHAを知らせる前に、足した試験を最後まで流し、終了コードを見る。** 新しい試験の最後の正例が落ちていたのに合格と扱い、誤ったSHAを2回知らせた。落ちた行の後の負例2つも、流れていなかった。
5. **速さの比べ方は、同じ機械語どうしの差で確かめる。** 最初の表は、同じ関数の写しにも1.42倍と出ていた。
6. 残り：通らない正しい例は #2505 の本文。速さは GCC 14 `-O2` と Clang 18 で未達（生成Cの `loop` の形が次の候補）。関数を何度も呼ぶ形で、CHECKの計算量が36%増える。`Option<Array>` は未対応。

## #2489 分解で受け取る名前を変える形（2026-12-24、第10回の準備、採用前の記録）

候補は Compiler Draft [#2501](https://github.com/wakairo/NewLang_Compiler/pull/2501) の `d0791cc0`。結果は [#2489](https://github.com/wakairo/NewLang_Compiler/issues/2489#issuecomment-8049243540) 、道具は NewLang_Evidence の branch `claude/project-thread-31rtar` の `p2489/`。第9回の締めには入れない。

1. **断っていた構文を受理するときは、C単体試験の「断る例」を先に探す。** 既存の .nl は1件も変わらなかったが、`p5_parser.unit` が落ち、最初の候補のCIを止めた。
2. **構文の追加は、既存の全例を新しい形へ書き換えて、生成Cまで比べるのが速くて広い。** 2,152件が約5秒で終わる。
3. **壊した版が1つ生き残ったら、別の道がある。** 適用型のmainには決まった形だけの道があり、その形の例を足すまで気付けなかった。

## #2493 片付いた呼出しの選択を経路に数えない（2026-12-24、採用前の記録）

候補は `c9bf65c5`（統合は [#2500](https://github.com/wakairo/NewLang_Compiler/pull/2500) ）。数字、表から変えた点、残件は [結果](https://github.com/wakairo/NewLang_Compiler/issues/2493#issuecomment-8048200236) 、道具は NewLang_Evidence の branch `claude/project-thread-31rtar` の `p2493/`。

1. **測定用の例1つで合格にしない。** Tの `call/closed` は初版で通ったが、呼ぶ側のリストを元へ戻す普通の形は5回で止まった。自分で残す試験を書いて初めて分かった。
2. **高い費用の処理は、今までの方法で足りないときだけ動かす。** 初版は、通っていた深い入れ子を11倍遅くした。順番を替えただけで、時間も判定も元と同じになった。
3. **検査を1つずつ外した版を、公開前に作る。** 外しても試験が気付かない比較（リンク先）があった。経路の上限を越えた後だけ動く処理では、誤りを「後で調べる経路」に置かないと届かない。
4. **branchの先端を他のTrackが見る。** 候補の投稿より先に、審査と統合が進んだ。候補になった時点で、先にSHAだけを書く。

## #2492 確かめた範囲を使い道まで運ぶ（2026-12-24、採用前の記録）

候補は Compiler Draft [#2498](https://github.com/wakairo/NewLang_Compiler/pull/2498) の `0016445f`。数字、予測の答え合わせ、残る停止は [結果](https://github.com/wakairo/NewLang_Compiler/issues/2492#issuecomment-8046638209) 、道具と #2493 との結び目は [Evidence p2492](https://github.com/wakairo/NewLang_Evidence/tree/1f7fbad52eda8b46b4d4a9a7832aece051c019f0/p2492) 。

1. **記録を `memcmp` で比べる構造体は、詰め物のbyteも比べている。** 構造体の代入は詰め物を写すとは限らない。隙間を名前つきの `reserved` で埋め、`-Wpadded` をその範囲だけエラーにして、将来の隙間も防いだ。
2. **共有の一覧を足すと、確保の回数が1回目と2回目で変わる。** 「N回目の確保を失敗させる」試験は、記録の前に1度流して一覧を作っておく。
3. **「通る」だけでなく、その呼出しでは入らない腕も試す。** 定義の検査は通るのに、確認に反する実引数で呼ぶと `subspan` が断られた。例の実引数には、確認を満たさないものを必ず混ぜる。
4. **関数の結果の計算をたどると、経路をまとめる変更の前提を破る。** #2493 は「中の確認は、戻った後に読まれない」を前提にしていた。閉じた呼出しに印を付けて止めた。並行する変更の前提は、文で交換する。
5. **範囲の計算が通っても、書ける関数の数（7/40）は動かなかった。** 着手前に、残りの関数の「足りない機能」の表と突き合わせれば、先に言えた。

## #2476 旧C17経路の移行、1回目（2026-12-24、採用前の記録）

候補は Compiler [#2482](https://github.com/wakairo/NewLang_Compiler/pull/2482)。旧経路を抑止した版で、CHECKは通るがC17を失う入力が35から26に減った。残りの順序と期限の案は [結果](https://github.com/wakairo/NewLang_Compiler/issues/2476#issuecomment-8023120770)、道具は [p2476](https://github.com/wakairo/NewLang_Evidence/tree/d6530e7f915b2afe2cfeac75d4bac627602d131d/p2476)。

1. **撤去の進みは、落ちる試験の数では測れない。** C17まで届いた試験が、次に旧い観測で止まる。C17で止まる試験は19から11に減ったが、観測で止まる試験は11から17に増えた。2つを分けて数える。
2. **観測は、生成Cの書き方でなく、確保と解放の時点のノードの中身で行う。** `malloc(56)` の数や変数名で探す試験は、生成のしかたが変わるたびに止まる。`tools/dcmp.py` と `dump.c` が例。最終状態だけなら Compiler の `tests/p2476/local_trace.py`。
3. **「未対応なので拒否」の期待は、最初に落ちた1つだけでなく、同じ試験の後ろにも隠れている。** `node_link_source` では、1つ直すたびに次が出た。各入力を基点と候補へ直接通し、`--check` と生成の結果を並べると、一度で全部見える。
4. **CHECKの記録と、C17側の再検査の条件が食い違うことがある。** `copied_from` は候補が複数のコピーにだけ記録される。C17側が1つのときにも要求していたため、9件中6件が止まった。予測には無かった原因。
5. **生成時の拒否は exit 3 のこともある。** `--check` は0なのに、旧い読み方の診断がそのまま出る例があった。判定が変わったかは `--check` で見る。

### 観測の移行17件（2026-12-24、採用前の記録）

commit `ac54269`（#2482 の2つ目）。抑止版で落ちる試験は29から12（C17生成で止まる11件と `p694`）。[結果](https://github.com/wakairo/NewLang_Compiler/issues/2476#issuecomment-8031044824)、道具は [observation](https://github.com/wakairo/NewLang_Evidence/tree/9b4c52da4d3eb4c2265bfa57ddb591c6cc818d8d/p2476/observation)。

1. **全メモリの読み書きは、`-fsanitize=thread` でcompileし、runtimeをlinkせずに自作の `__tsan_*` で受けられる。** 生成Cの名前やhookが要らない。Compiler の `tests/p2476/heap_trace.{c,py}`。
2. **観測を替えるときは、以前の「壊した版」を文面のまま新しい観測へ通す。** 50件中37件だけが検出され、6件はhookの引数だけの誤りで、機械語が正しい版と同じだった。
3. **壊していない版が期待どおりになる対照を必ず付ける。** 最初は期待する手順を書き間違え、5件を誤って「検出した」と数えた。
4. **コピーしたポインタの誤りは、読まれなければメモリに現れない。** そのポインタ越しに値を読むソースを足す。

## #2479 責務の持ち運び（2026-12-24 採用）

Compiler [#2483](https://github.com/wakairo/NewLang_Compiler/pull/2483) はmainに採用済み。残る停止のうち、2本以上の辺で責務を合わせる形（安全な最小例10件は Evidence の p2479/owner-joins）は第9回の候補。確保結果をMATCHの外へ出す形、`ptr` と責務を持つ積、Domainや `OneBacking` を返す関数を通した。数字と残る停止は [結果](https://github.com/wakairo/NewLang_Compiler/issues/2479#issuecomment-8023876073) 、道具は [Evidence p2479](https://github.com/wakairo/NewLang_Evidence/tree/78e4b08c3163a0f8b5590744232c347bdee6a18d/p2479) 。

1. **並行する変更は、公開する前に一度手元で合わせて測る。** 単独では落ちない #2475 と合わせると、compilerが落ちる入力が約40件あった。片方が早い出口を通すようになり、もう片方の「どの辺も同じ数のDomainを持つ」という前提が崩れたため。
2. **正常な腕が1本なら、合流を作らず元の世界で検査し直す。** 元の同一性がそのまま残るので、結果の型ごとの規則が要らない。
3. **積は、構築ではなく分解してから一部を返す形で壊れやすい。** 移した部品をもう一度終わらせる内部エラーは、手書きの例では出ず、乱数の例が見つけた。
4. **仮引数の `ptr<usize>` は、layoutが確保のときに初めて決まる型として扱う。** 関数だけの検査では未確定なので、先に `nl_allocated_prepare_layout` を呼ぶ。

## #2475 実行時に選んだリンクへの書込み（2026-12-24、採用前の記録）

候補は Compiler branch `claude/project-thread-31rtar` の `32e0688`。統合版は Draft [#2485](https://github.com/wakairo/NewLang_Compiler/pull/2485) 。道具は [Evidence p2475](https://github.com/wakairo/NewLang_Evidence/tree/94168bf52f220fdd37906eeae0b2fb14a0fba610/p2475) 。リンクの候補を集合のまま合流させ、集合で足りないときだけ、経路ごと（最大16）に本体を検査し直す。Tの公開分は、単独でnativeが44から182／600、誤受理0。残る停止は [結果](https://github.com/wakairo/NewLang_Compiler/issues/2475#issuecomment-8031632023) 。

1. **値の形を変えたら、古い1つだけの形を読む場所を全部洗い出す。** 候補を持つ `ptr` は `reference.place` が0になる。`destroy` がそれを添字に使い、compilerが範囲外を読んでいた。`places[....place - 1]` を検索して1つずつ確かめると、数分で見つかった。
2. **乱数の例は、生成器に無い操作を守らない。** 約8,000件で誤受理0でも、「選んだ `ptr` を解放する」が生成器に無く、上の誤りを見逃した。新しい値の種類ごとに、使える操作を1つずつ並べた小さな表をASanのcompilerへ通す。
3. **「安全かもしれない」と弱める規則は、掛ける種類を絞る。** 候補の1つの違反を精度の停止へ弱める規則は `ptr` には正しいが、`ref` には誤り。`ref` はどの候補のscopeよりも長く生きてはならない。作者が `unchecked` で引き受けた関係は逆で、片方の経路だけの違反を「違反」と呼んではいけない。
4. **「ほかに失敗は無い」と書く直前に、ログをもう一度見る。** 走行中の結果を古い表示のまま報告し、直後に4件の失敗を見つけて訂正した。
5. **受理が広がる変更では、古い試験の拒否が、`.nl` の外のPythonの例に残る。** `p1863` の18例と `p2429` の1例は、全CTestで初めて出た。全CTestは、最後の1割でも新しい失敗が出る（`p2422_join`）。受理へ替える前にCの判定を受け、期待は実行結果の比較へ替える。
6. **上限を足したら、「達したときに拒否へ倒れるか」を、その場で試す。** 統合版 `b026fb8a` は、`return` が64個を超えると前の番号が残り、解放後の読取りを受理した。Track Fが実装を読んで見つけた。普通の大きさの乱数は上限に届かず、約1万件でも出なかった。直しは上限を増やすことではなく、番号の表を無くして真偽1つを状態に持たせること（`95b2d56`）。
7. **上限を2〜3へ下げたcompilerを作り、いつもの例を流す。** 大きな例を作らなくても、小さな例が上限の先を通る。上限1つにつき数分。道具は [Evidence p2475/limits](https://github.com/wakairo/NewLang_Evidence/tree/claude/project-thread-31rtar/p2475/limits) 。
8. **短い例の集合は、長いプログラムで断られることを示さない。** 選んだリンクが1か所あると、無関係な処理が増えただけで約14,600字から `CONTROL-PATH-LIMIT` になる。長さを延ばす測定を、受理を広げる変更の標準に入れる。

## 第7回の実装経過（2026-12-24、採用前の記録）

対象の基点は Compiler main `103c058d`、GCC 14.2、LLVM 23.1.3。段階ごとの全件・独立審査と採否は C が記録する。 [本線 RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2463) · [具象 sum RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2468) · [段階C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2469)

- **#2463 普通の関数への元の資源の受け渡し。** 原本 `t2_fn` は基点の宣言で `P8-SIGNATURE-PRECISION`。通常の Domain 貸出、元の Allocation と Domain の値渡し、同じ契約の中間 helper を通した。実呼出しで元の ptr、incarnation、backing と貸出を照合する。修復候補 `5377f2cf6e3c21eb0f9ee04bd9470cf09aa9f762`、tree `b21ba9d1eba4f7f56687e1dd6c61b82d3ae7a4a4`。CとPの実行対照で実値と解放順序を照合した。修復 GCC Debug 本体1,706/1,706、1,947.95秒。元の認可済み T991 合成2件は同じ固定版で2/2。旧版の4件と p2463 の2件は全件で通過した。追跡コーパスは GCC／ASan とも2,393/2,393。 [Pの基線](https://github.com/wakairo/NewLang_Compiler/issues/2463#issuecomment-8008810221)
- **旧REDと修復。** `7fda7b82` の全件は2件RED。既存共有 writer の専用入口を復元し、未使用 Domain formal の旧精度制限は正常対照に移した。`6ff274a8` は1,708件中 LiveTail／typed_owner の4件RED。通常の owner world 選択を専用 receiver・producer・custody から外すと、原本の専用生成Cが旧版とバイト一致した。既存 handoff と typed_owner 5/5を重点再測定。コーパスの拒否変更2行は exit 3を保つ。P1517は正常腕の非Copy可用性、P778は `LiveTail` の型profile が先頭に出る。
- **#2469 段階C 単位1。** `6f14dd4909cad6e5012e33bc302265f38728cc52`、tree `a9875d1fa1ad35b2c5fb39b3c6acff973fab6b61`。実行時の分岐で同じ Domain の二つの元を選ぶ IF／値MATCH、Some/None、実固定 field の読取りを確認。C17 はその場の実対象を使う。同一のB 4,000 seed を修復親と比較し、native 670→805、1,199負例は両方拒否、目的診断137→187、163件は元のoracle上限。通常コーパス2,394/2,394。GCC Debug 全件1,709件は固定版で3並列の走行中。独立照合と正式判定は未完了。専用経路の退役は後続判断。
- **#2468 R1・R4・N4。** 初版 `3cf1be93` は一度の試行から連続する whole let 移転・消費MATCH、実Domainを運ぶ1 variant のsum を確認。次頭 `2e01b04bde624316fb5e8e370da8e0f76659594b`、tree `fb5a45d5c4c7ab792a2ed62ac361009a0f61d872`。§26.1 原文の実Heldの `pass_ticket` と、実 root を保持した合法な借用 `Held(_)` が CHECK/C17/native。消費側の同じワイルドカードは `P6-PAYLOAD-DISCARD`、貸出中の移転は `P3-REF-CONFLICT`。実Vacantの入力は不可能なHeld腕で `P3-DEAD-DOMAIN`。その腕に実Domainの発行は足していない。途中評価を含むR1は初版で `ALLOCATED-OUTCOME-PRECISION`。順序候補 `86a9bd98f1e87301bcd51ee44a94bb5a0e64d009`、tree `f255f8818bb8d887c78a504e807fe9f376c095ed` では最初のletで1回確保し、途中の独立確保の後に元の結果を消費MATCHへ渡す。成功と各確保失敗、MATCH後の明示Returnを GCC／Clang O0/O2で40/40。先に退出する例は `ALLOCATED-LIVE-OUTCOME`、消費がない例は `ALLOCATED-OUTCOME-PRECISION`。同じ字句ブロック内で保留1つを扱い、独立原本15例の判定は未完了。
- **ログの来歴。** Pの同一作業域の `cycle7-p-evidence/` に、基点、`fixed-gcc-ctest.log`、`final-gcc-ctest.log`、修復 `repair-full-gcc-ctest.log` と `repair-t991-ctest.log` を個別に保存。段階Cは `2469/first-dynamic-native.log` と `2469/b-stage-delta.tsv`、具象sumは `2468/checkpoint-boundaries.log` 、`2468/borrowed-move-native.log` と `2468/ordered-ledger.log`。未公開ソースの所在は C が管理する。

## #2458 段階B（自己参照ノードの形）の振り返り（2026-12-23 採用）

ノードのfieldの順序・型・個数・名前、リンクの本数に依存せず、宣言からnativeまで通るようにした。Cの基線は 0/26 から 26/26。独立Rの新しい原本では、同値の対が 0/12 から 12/12、誤受理と退行は0件。 [#2458](https://github.com/wakairo/NewLang_Compiler/pull/2458) · [独立R](https://github.com/wakairo/NewLang_Compiler/issues/2457#issuecomment-7990185811) · [道具と結果](https://github.com/wakairo/NewLang_Evidence/tree/15ea87ceb44af73097cac3fe1e4c7c4a9d91cca4/p2429/stage-b)

1. **決まった形の経路を広げず、普通の経路へ載せる。** 「2本リンク用」を足すと、次の形でまた止まる。リンクを持つstructを普通のCopy積として読むと、形・並び・本数・別の型へのリンクが、個別の実装なしで通った。
2. **既存の決まった形の経路は残し、先に試して、答えが無いときだけ普通の経路で読む。** 既存のnativeを落とさずに広げられる。ただし、先の経路が宣言そのものを断ったときは、後の経路の診断を出す。先の診断は利用者の役に立たない。
3. **「行き先が不明」と「この腕には来ない」を分ける。** 腕に来ないときだけ、仮の行き先を作り、腕の終わりで消す。仮の行き先に印を付けないと、Domainの不一致や、入れ子での内部エラーになった。省ける検査の範囲は [Mの回答](https://github.com/wakairo/NewLang_Compiler/issues/2429#issuecomment-7987870230) に従う。
4. **同じ形のまま順番・改名・無関係な宣言だけを変え、判定が同じかを見る試験は安い。** 評価器が要らず、名前や並びへの依存を数十秒で洗い出せる。既存の `.nl` 全部のfield名を機械的に変えるだけでも効く。
5. **負例は、別の理由で先に止まりやすい。** 「二重の解放」のつもりの例が、同じ名前を2回束縛したことで止まっていた。診断の種類ごとに数えると気付く。
6. **生成器に無い宣言を、公開の前に10件ほど手で試す。** 入れ子のstruct、互いに指す2つの型、4本以上のリンクなど。乱数は、生成器が知っている形しか作らない。
7. **compilerの出力や診断を一時fileに置かず、入力は1回だけ読む。** 一時fileだと、書込みを制限する試験（p990、p1062など）で診断が消える。入力を2回開くと、標準入力からの読取りが壊れる。

## #2459 小さい言語制限の振り返り（2026-12-23 採用）

別々の確保にある値の `swap`、`take` の2つの結果、`break` する腕での解放、loopの `m8`〜`m64` のparameterを直した。 [#2459](https://github.com/wakairo/NewLang_Compiler/pull/2459) · [道具](https://github.com/wakairo/NewLang_Evidence/tree/30644eb15368d686b97e75d4d35bc41aa21bd43f/p2455)

- **手で書いた例が全部通った後に、乱数の例が停止を4種類見つけた。** 「場所を使い直した後の分岐」のような組合せは、手では出にくい。
- **停止の原因は、依頼に書かれた見立てと違うことがある。** `P14-LOOP-STATE` は確保が原因と見られていたが、条件は2つあり、どちらも確保ではなかった。1つはloopのparameterの剰余型、もう1つは外側に保存したpointer。後者はCHECKまでで、nativeには届いていない。
- **負例の条件は、仕様で確かめてから拒否する。** 「同じ場所を2つのwriteで借りる」swapは、§17.4では正しい書き方だった。拒否せず正例にし、Cに裁定を求めた。
- **全 `.nl` の文の区切りごとに無関係なloopを足す道具**（`ins.py`、約45秒）は、隠れた前提を見つけやすい。

## #2447／#2429 段階A（複数の確保）の振り返り（2026-12-23 採用）

確保の個数とloopの中かどうかで決まる専用の上限を外した。統合版は [#2452](https://github.com/wakairo/NewLang_Compiler/pull/2452)（main `edda6c4c`）。

**先に自分への訂正。** 公開時は「数、並べ方、loopの中かどうかで受理が変わらない」と書いた。独立Rで確かめられたのは「数」だけで、正例は18件中5件しか通らなかった。C側の例では57/65だった。**自作の例は易しい側に偏る。到達を言うときは、独立Rの数字を使う。** この18件は、段階Bと #2459 の後に17件になった。

1. **乱数の生成器の材料は、型の「登録のされ方」で選ぶ。** u8とstructだけで700件が全部通った後、既存の試験1本が `usize` への確保の誤りを見つけた。`usize` はlayoutが確保のときに初めて決まるので、別の道を通る。型を足すと、loopの側にも同じ原因の誤りが見つかった。
2. **「安全だが上限超え」の負例は、正例へ書き換えるときに期待値を手で書く。** 要求と解放の順番を先に紙で決めてから流すと、試験が実装の写しにならない。
3. **検査時間は、数だけでなく分岐との積で測る。** 確保16個は0.2秒でも、分岐と呼出しが多い乱数の例は10秒だった。原因は、分岐ごとの全体の再検証だった。まとめて0.8秒にした。
4. **全CTestは2周を見込む。** 受理を広げる変更は、1周目で古い期待が必ず落ちる。`node_join_test.c` のようなC言語の試験の中の例は、`.nl` の前後比較に出ない。

## #2437／#2435 普通のloopと値の証明の振り返り（2026-12-23 採用）

普通のloopで外側の場所を更新し、structとsumを持ち回れるようにした（[#2444](https://github.com/wakairo/NewLang_Compiler/pull/2444)）。続けて #2435 の残り3件と、途中のreturnで配列の中身が違う形を直した（[#2445](https://github.com/wakairo/NewLang_Compiler/pull/2445)）。統合版 [#2446](https://github.com/wakairo/NewLang_Compiler/pull/2446) でmain `6eb45536` に採用。独立Rの誤受理、値の不一致、退行は0件。修復は、試験の時間の上限1回だけ。

**効いたこと**

- **規則を1つにしてから書いた。** 「周回の先頭には、入口とすべてのcontinueが示す事実だけを残す」。更新先の種類（変数、フィールド、sum、参照先、配列）ごとの分岐を作らずに済み、配列だけにあった「借りているのは1つ」の仮定も消えた。
- **同じ本体を8種の置き場所で書いて比べた**（`loopfuzz.py`）。置き場所で受理が分かれれば、規則が置き場所に依存している。値の違いも1件見つかり、原因はGCCの既知の不具合（PR114207）だった。以後、サポートするGCCは14.2以降になった。
- **負例は、どの検査で止まったかをmainと並べた。** 拒否された事実だけでは、危険な例が目的の検査まで届いたかわからない。

**次に変えること**

- **確保失敗の注入試験の時間を、公開前にCIの実測から見積もる。** 本体の検査が2回になると、この種の試験は約3倍に伸びる。手元のASanでは一部だけを測り、`p2377_write_rollback` を見落として必須CIを1回落とした。mainのCIログの全試験に倍率を掛ければ、手元で全部を流さなくても洗い出せる（`compare.py`）。
- **変わった関数を呼ぶ古い試験を先に探す。** `.nl` の前後比較は、Pythonが作る例を含まない。`p2300`、`p2290`、`p5_integer_conversion` は全CTestで初めて見つかった。
- **古い試験が期待する診断は、正しいとは限らない。** `P3-UNKNOWN-CALLEE` を期待する試験が、誤診断を固定していた。

## 公開前の手順と道具（2026-12-23 時点）

- **受理を広げるPRは、公開の前に手元で全件を流す。** 通常PRの必須CIは候補だけになり、古い試験の失敗が見えない。段階Bでは1周目に27件落ち、内訳は古い期待14件、自分の誤り11件、環境2件だった。`corpus.tsv` を変えたら、行数と理由をPR本文に書く。 [規則](https://github.com/wakairo/NewLang_Compiler/blob/103c058dc362e74732f79d1f86017387973bcdb5/docs/Compiler_CI_2453.md)
- 順番は、全 `.nl` の前後比較（約15秒）、乱数と独立評価器、compiler自身のASan、全CTest。全CTestは約1,700件、4コアで18〜25分。
- CTestは、`gcc`・`cc`・`g++` を14.2以降へ向けたリンクをPATHの先頭に置いて流す。中で `gcc` を直接呼ぶ試験がある。`newlangc` だけでなく全targetを作り直す。
- 環境が原因の失敗は2件：`p694_named_output`（rootだと落ちる）と `p1544_native`（ClangのUBSanランタイムが要る）。
- 停止の原因は、`src/` の写しで関門を1つだけ外して比べると切り分けられる。写しと結果は本体の外に置く。
- 道具：[p2430](https://github.com/wakairo/NewLang_Evidence/tree/15ea87ceb44af73097cac3fe1e4c7c4a9d91cca4/p2430/tools)（前後比較、乱数、ASan）、[p2437](https://github.com/wakairo/NewLang_Evidence/tree/15ea87ceb44af73097cac3fe1e4c7c4a9d91cca4/p2437)（loop、試験時間の見積り）、[p2429](https://github.com/wakairo/NewLang_Evidence/tree/15ea87ceb44af73097cac3fe1e4c7c4a9d91cca4/p2429)（確保、ノード）、[p2455](https://github.com/wakairo/NewLang_Evidence/tree/30644eb15368d686b97e75d4d35bc41aa21bd43f/p2455)（swap・take・break、縮小）。

## #2404／#2406・#2407 の振り返り（2026-12-21 採用）

退出・合流の #2407 と、商・剰余の結果値域の #2406 を同じ基点から別々に実装し、公開後に各1巡修復した。最終 HEAD は `0320b46` と `52b9d85`。C が統合 #2408 の必須 CI 8/8 を確認し、同じ tree を main `a892bbd` に採用した。ACTUAL から約2時間14分、最後の P HANDOFF から約1時間04分。 [ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2404#issuecomment-7905189275) · [C PASS](https://github.com/wakairo/NewLang_Compiler/pull/2408#issuecomment-7908247568) · [採用記録](https://github.com/wakairo/NewLang_Compiler/issues/2404#issuecomment-7908298725)

### 退出の対応は、参照先の集合と同じ寿命を持つ

#2397 の再分析で、退出集合の共通発行だけで直接防げたと見積もれたのは、差し戻し6件のうち V6 の1件。IfField の発行資格と実腕の再生資格も揃えると V4・V5 を含む3件に広がる。先行元の閉鎖、参照引数の入口資格、正常辺の合流はそれぞれ別の理由で止まった。今回の初版は実腕を親へ集約する時に対応を記録し、IfField validator と C17 が同じ発行済み対応を使うようにした。 [P FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2404#issuecomment-7905224662) · [B の見積り](https://github.com/wakairo/NewLang_Compiler/issues/2404#issuecomment-7905312512) · [初版 HANDOFF](https://github.com/wakairo/NewLang_Compiler/issues/2404#issuecomment-7905796315)

初版では、唯一の正常腕を親の値 ID 空間で再検査する間も、同じ fragment の一時退出集合に対する対応を custody に記録できた。元の集合を復元すると対応だけが残った。入れ子 IF の CHECK・C17・native は成功し、C が owned 証拠を観測して差を見つけた。修復は再検査中の親の一時集計と、実腕の対応発行を分けた。新しい子は自身の実退出を記録し、封印時に発行済みの対応を完成した親子の集合に照合する。封印での照合だけを加えた中間版では、IF→IF、IF→MATCH、MATCH→IF の全形が同じ不整合で止まった。修復版では三形それぞれの実 Return `61`／`73` が親に各1件、正常経路だけが元の `23` を返して current を `99` に更新した。 [C の初回観測](https://github.com/wakairo/NewLang_Compiler/pull/2407#issuecomment-7905975707) · [再検査と集約](https://github.com/wakairo/NewLang_Compiler/blob/0320b46aae37204a154e92813f595b2c5e80da2c/src/semantic_check.c#L9084-L9116) · [封印](https://github.com/wakairo/NewLang_Compiler/blob/0320b46aae37204a154e92813f595b2c5e80da2c/src/h_origin_internal.c#L368-L380) · [修復実測](https://github.com/wakairo/NewLang_Compiler/issues/2404#issuecomment-7906710795)

次に発行を共通化するときは、**何がいつ置き換わり、どの元の状態がどの出口と一緒に残るか**まで発行契約に含める。今回なら一時集合への差替え・復元が境界であり、最小の判別対照は、その中に同じ発行処理をもう一度通す入れ子だった。正常二腕 MATCH は、同じ一つの実位置を更新し、同型の Copy 値を返す範囲で合流させた。同じ初期値 `23` から返却値／current が `23/33` と `41/37` に分かれ、sibling が `27` を保つ対照で、結果と状態が同じ実腕に由来することを観測できた。R の凍結 valid は修復 HEAD で全段通過。凍結 invalid は `ALLOCATED-SOURCE-PROFILE` で止まり、責務辺は P の公開対照が `P5-SCOPE-OBLIGATION` と出力保全まで観測した。 [C 再審査](https://github.com/wakairo/NewLang_Compiler/pull/2407#issuecomment-7906868188) · [R FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2401#issuecomment-7906848836)

### 値域の変更は、その値を使う既存演算まで届く

#2406 の初版は狭い結果の変換、Copy、ゼロ・符号境界を重点検証した。商・剰余に付いた値域は後続の加算にも使われ、初版 Required の GCC／Clang で P1549・P1554・P1579 の旧拒否3件が CHECK 0 になった。上限を `M = SIZE_MAX` とすると、元の3式の上限はそれぞれ `floor(M/7)+1`、`11`、`floor(M/3)+2` に収まる。原本と旧 oracle を保存し、現行試験では3原本を実行して、観測用の兄弟形で実値 `3・1・32` を確認した。真の overflow、未証明の加算やゼロ除数を含む9件は拒否と出力保全を確認した。 [初回 Required RED](https://github.com/wakairo/NewLang_Compiler/pull/2406#issuecomment-7906042554) · [修復と旧原ログ](https://github.com/wakairo/NewLang_Compiler/issues/2404#issuecomment-7906503369)

影響範囲は、改修の目的だった変換先から逆算すると狭く見えた。値域を発行する箇所から、Copy 経由で届く既存の算術・変換と、それらが未証明時に出す診断をたどれば、公開前の重点検査に旧3行を選べた。旧拒否が通ったときは、その式が要求する数学的な上限と除数の条件を明示すると、能力向上を実値で資格化し、失効や範囲外を示す近接負例も選べる。参照引数の調査でも入口を単独で測ると、具象 sum／Option の直接 read・replace と固定 Array の直接 read は通り、helper 抽出と未使用 formal はいずれも登録時の `P8-SIGNATURE-PRECISION` までと分かった。署名の資格を調べる次の対照を、操作や生成の追加と切り分けられる。 [#2406 再審査](https://github.com/wakairo/NewLang_Compiler/pull/2406#issuecomment-7906869533) · [署名の対照](https://github.com/wakairo/NewLang_Compiler/issues/2404#issuecomment-7905796315)

### 変更の独立性を審査と実行順にも使う

差分を独立させたことで、証拠発行の修復と、旧拒否を実行対照へ移すテスト修復を別々に判定できた。C はレビュー済みの二つの固定 HEAD を自動統合し、同じ base の統合 CI が #2406 の最後の必須ジョブ完了まで34分26秒並走した。ローカルの重点試験と、採用する統合 tree の Required 全件をそれぞれ活用できた。 [統合起動](https://github.com/wakairo/NewLang_Compiler/issues/2404#issuecomment-7907058221) · [C の時刻と採用](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7908297522)

ローカルでは P2175 と P990 の一時ファイル作成で inode が尽き、再実行を生んだ。同じ修復版で作業域を整理した後、両方とも通過した。次回は、出力を多く作る runner と複製・保全作業のピークを重ねる前に、前回の実測から必要な空きを見積もる。完了済みの複製は復元を照合して早めに片付ける。今回の FIRST・RED・再実行と固定採用記録は後から独立に復元できる。 [初回と再実行の証拠](https://github.com/wakairo/NewLang_Evidence/tree/3b70e4fa10e195e51a3e6e3fabe741b371f4d320) · [整理後の復元先](https://github.com/wakairo/NewLang_Evidence/tree/b9016809c0d7841faddb1b349b68f021fca05fe6)

## #2397／#2400 の振り返り（2026-12-21 採用）

名義型の scoped ref を通常関数に渡す経路と、確保腕で責務を閉じて明示 Return する経路を実装した。公開7版、修復6巡。ACTUAL から採用まで6時間02分、Draft 公開から採用まで5時間20分。採用版 V7 は独立 R の固定正例2件と負例3件、F の審査、必須 CI 8件がそろった。R は P の HANDOFF 後に自分の原本で再測定した。 [P ACTUAL](https://github.com/wakairo/NewLang_Compiler/issues/2397#issuecomment-7897777719) · [C 採用](https://github.com/wakairo/NewLang_Compiler/issues/2397#issuecomment-7903968727) · [R V7 FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2390#issuecomment-7903468801) · [Joji の提言](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7904960586)

### 確保の成否を決める前から、生きている責務が違っていた

V1・V2 で R の二資源正例は同じ `ALLOCATED-RETURN-PRECISION` で停止した。P の V2 の修復は、先行資源を解放済みの状態で後続確保に入る自作例には効いた。R の正例では、先行元の全範囲と解放責務が生きたまま後続確保へ入り、失敗した腕で初めて先行元を閉じる。同じ診断でも入口の状態が異なり、先行元が live の場合の閉鎖と退出は未解決だった。V3 は C が共有したこの意味条件を対照にし、同じ元の Allocation と全範囲 Storage の対応から閉鎖を扱った。 [P V2](https://github.com/wakairo/NewLang_Compiler/issues/2397#issuecomment-7899274594) · [C の判別](https://github.com/wakairo/NewLang_Compiler/issues/2397#issuecomment-7899374963) · [P V3](https://github.com/wakairo/NewLang_Compiler/issues/2397#issuecomment-7899794292)

既存メモには、同じ停止が続いたときに旧 HEAD で原因を判別する方針があった。今回補うべきなのは、最初の対照を**実資源が生きる区間と、各出口で消える責務**から作る考え方。二資源なら、後続確保に入る時点で先行元が live／終了済みの違いを作り、それぞれの成功・失敗でどの元を閉じ、どの値と状態を返すかを先に説明する。独立原本と P の対照が同じ実状態を試しているかは、C が共有できる意味条件で照合する。

### IF の腕と関数全体では退出の範囲が異なる

V3 の残件には、固定子の read／write と通常 MATCH・IF の合成もあった。その修復後、V4 は実 Return と caller の結果を保った一方で、P2175 の公開 IF 結果と IfField view を失った。V5 は view を戻したが、腕の結果を実際の `read` に替えると CLI CHECK／C17 が成功しても validator が拒否した。V6 は腕の再生を共有したが、先行する早期 Return があると、発行側が照合した後段 IF の2出口と、validator が要求した関数全体の出口（実際は3件）が食い違った。V7 は発行前に対象出口との一致を確かめ、3出口の形では既存の通常 Return 経路で実結果と状態を検証した。凍結元の真正な IfField view は発行・検証とも成功した。 [V3 の差し戻し](https://github.com/wakairo/NewLang_Compiler/issues/2397#issuecomment-7899864531) · [V4 の CI 回帰](https://github.com/wakairo/NewLang_Compiler/issues/2397#issuecomment-7901079727) · [V5 の read 対照](https://github.com/wakairo/NewLang_Compiler/issues/2397#issuecomment-7901643549) · [V6 の早期 Return 対照](https://github.com/wakairo/NewLang_Compiler/issues/2397#issuecomment-7902340759) · [C の V7 実測](https://github.com/wakairo/NewLang_Compiler/issues/2397#issuecomment-7903468979)

同じ意味判断を、腕の再生・証拠発行・公開 validator のそれぞれが異なる範囲で持ったことが後半3巡の共通点。V7 は `exit_matches` を共有したが、出口集合の件数判定は発行側と validator に残る。P2175 の既存単体で V4 の後退は早く発見できた。V5・V6 のようなズレを減らすには、個別の条件をそろえるたびに、両者がどの範囲のどの出口を照合しているかまで構造として揃える必要がある。 [CHECK の出口集約](https://github.com/wakairo/NewLang_Compiler/blob/2721f63487ad01466793e5e97ce4502b5092b0ce/src/semantic_check.c#L9244) · [発行](https://github.com/wakairo/NewLang_Compiler/blob/2721f63487ad01466793e5e97ce4502b5092b0ce/src/if_field.c#L552) · [再検証](https://github.com/wakairo/NewLang_Compiler/blob/2721f63487ad01466793e5e97ce4502b5092b0ce/src/if_field.c#L1252)

### 退出の意味を CHECK の一つの発行元に置く

次の設計調査では既存の `NLControlExits` から始める。CHECK が実際に到達する辺ごとに、退出先、評価済みの結果、caller に残る状態と閉じた責務を対応づけて確定する。各 IF／MATCH が扱う腕の出口は、その実記録への対応として表す。局所の正常合流は正常辺だけを使い、関数境界では明示 Return と通常完了の双方について責務を確認する。証拠の発行資格は CHECK で一度決め、validator は発行元・所有関数・元の辺・結果と状態の対応を独立に検証する。C17 は確認済みの記録を lowering に使い、生成先の格納・評価・出力条件を検査する。検証で独立した再生が必要なら、何を反証するための再生か示し、同じ意味判断を重ねている箇所と区別する。 [Minus 0.7 §§18.7–8](https://github.com/wakairo/NewLang_Compiler/blob/f3976f1e7a819fc07d6cb24a9126f1f01847b093/docs/reference/NewLang_v0_spec.md#L4566-L4622) · [§27.9](https://github.com/wakairo/NewLang_Compiler/blob/f3976f1e7a819fc07d6cb24a9126f1f01847b093/docs/reference/NewLang_v0_spec.md#L7678) · [C17 の IfField 消費](https://github.com/wakairo/NewLang_Compiler/blob/2721f63487ad01466793e5e97ce4502b5092b0ce/src/checked_c_copy_field_if_internal.h#L52)

最初の比較は、全腕 Return の凍結元、先行 Return を一つ足した兄弟形、同じ実状態を保てる最小の MATCH 正常合流で行う。意味上の変更はどの実出口が増え、どの状態が合流するかに絞る。旧版の観測を追って、P2175 の契約喪失、read を含む腕の発行資格、局所と関数全体の範囲差のどれを共通機構で防げるか見積もる。案Aを行う場合は、この出口の対応と独立検証の責務を先に読んでもらう。方式の採否は、既存の証拠・実値と拒否を維持しつつ、重複する判定を実際に退役できるかで判断する。二つの正常 MATCH 腕が別々に更新する場合の一般化は、合流後の状態を証明できる範囲を別に見積もる。

### 型の列挙と、残る不足の切り分け

通常 ref の資格にも同じ設計上の課題がある。完成した対象型、実 root／projection、scope・mode・incarnation と、callee が実際に行う操作の条件を調べる。提言の sum／固定 Array は引数を使わない本体でも署名で止まっており、型の列挙と操作の証明を分けるための対照になる。既選択の struct／scalar と同じ根拠を sum・Array・Option に使える範囲を §§18.1a、18.1c と照合する。外側貸出を後続確保で使う #2394、非 Copy grant の値渡し #2398 S02、商・剰余の値域 #2399、三資源の本体と分割代入の改名は、それぞれ最初の停止が違う。次の投資を選ぶときは実用上止めている責務を比較し、未達のまま計上する。 [固定仕様](https://github.com/wakairo/NewLang_Compiler/blob/f3976f1e7a819fc07d6cb24a9126f1f01847b093/docs/reference/NewLang_v0_spec.md#L4369) · [S02 の測定](https://github.com/wakairo/NewLang_Compiler/issues/2398#issuecomment-7899525098) · [採用後の公開対照](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7904960586)

診断は、実際に未解放の元を特定できた場合と、コンパイラが終了状態を証明できなかった場合で意味が違う。確保の元・問題の出口・残った責務を同じ記録から示せるなら、利用者がコードを直すべきか、未対応を回避する必要があるかを判別しやすい。Issue の引き継ぎも停止層・原因・範囲を先に書き、固定 pin と復元の情報は根拠へつなぐ。今回の Evidence 保留分には C が承認後に復元を確認した記録がある。 [診断への提言](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7904960586) · [V3 Evidence 復元](https://github.com/wakairo/NewLang_Compiler/issues/2397#issuecomment-7904821555)

## #2338／#2342 の振り返り（2026-12-19 採用）

固定 Copy Array の値渡しと字句 span を接続した。公開6版・修復5巡。独立 R の `x9d` は初版の CHECK P6 を越えた後、後続 call の P7 が4版連続し、最初の観測後に3回再発した。P の対照に入れた別 span の長さや追加の上限で添字を一つに絞れても、普通の複数要素 span では保持する腕に誤った証明義務が残った。失効と別 extent の修復には効果があったが、同じ停止を解く試験として使い切れなかった。最終 `0add76f` は独立の正例2件が strict C17/native で各4値一致、範囲の負例は期待どおり。Required 8/8、採用 main `2b76722`。初回公開から採用は4時間06分49秒、最終 HANDOFF から採用は51分20秒。 [P の5巡の分類](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7865347970) · [R FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2339#issuecomment-7863782065) · [C 採用](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7864393832)

### 再発時は、対照が通った理由を一般則に戻して確認する

**次の1〜2サイクルで試す。** [#2343 の C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2343) で使う一行。

独立 R が同じ固定例・同じ層で同じ診断を2回観測したら、P は次の公開前に残った最初の責務と旧HEADで原因を区別するREDを短く記録し、判別不能ならCへ返す。

- **原因分析。**固定原本の識別子、最初の停止層と発行箇所、前版で閉じた義務、残る義務、判別した結果を示す。同じ診断でも原因は照合する。P 自作の対照で旧 HEAD の RED を固定できない段階では、未解決の義務を C に返し、開示できる意味条件を確認する。C 側の P 向け Issue テンプレートにも発動条件を1行置く提案がある。同型の再発があれば C と正本化を再検討する。 [Joji の提言](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7865455833) · [試行の追記](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7865511063)
- **FIRST では補助条件を外した正例を置く。** 今回なら同じ複数要素 span の `i < len(s)` と不変の実添字だけで、書く単独 call、`i == len(s)` で飛ばす単独 call、書く→飛ばす→書くを比較する。異なる範囲内の位置、同じ添字の Copy、別添字・mode・scope の負例で、元値、子と隣接値、借用終了を確認する。同じ証明が必要な形を一つずつ替え、定義時・実呼出しの CHECK で早く判別し、候補で実値・失敗時保全まで測る。追加した照会に割当があれば、その実経路で資源失敗の伝達、rollback と no-clobber を測る。 [編集前の判別対照](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7863415898)
- **反復する干渉は責務単位で直す。** 編集前に定義で検査する腕、実書込みの到達辺、書かない正常辺を分け、各辺で使える値・位置と post-state を短く示す。範囲の事実と同じ元・loan・配置の同一性を分ける。実書込みの単一 child と真正な Change、スキップ時の値と借用終了、矛盾や失効後に使える根拠、照会失敗と OOM をそれぞれ CHECK の発行点と C17 の再照合点まで対応づける。複数の責務を触る差分は独立に検査できる増分に切り、共通経路が第2の消費者にも効くか確かめる。既知 true の書込み後に scalar の既知性を落とす合流は、次の共通化の対照候補に残す。 [最終 F 所見](https://github.com/wakairo/NewLang_Compiler/issues/2340#issuecomment-7863784951)
- **案Aは初版・再発のリスクに応じて使う。** 発行・合流・生成をまたぐ変更や上の再発では、公開前の固定私有 HEAD で P の別サブエージェントにコードと仕様を先に読んでもらう。P の正例を見る前に、不要な条件を外した正例か、根拠が失効する負例を一つ選んでもらい、旧版と候補で測る。所見と処置を HEAD に結び付け、公開後の正式 F と、原本・oracle を開示前に固定する独立 R の来歴を保つ。#2342 で確認できた案Aは最終版で、残った `store` の兄弟形を P が追加実測した。 [最終 HANDOFF](https://github.com/wakairo/NewLang_Compiler/issues/2338#issuecomment-7863711715)

### 次の題目と未知入力の測り方

- **優先候補は固定デコーダーの最初の停止。** `g9e` は CHECK `P3-UNKNOWN-CALLEE`、5 fixture 未実行。提言の `2b76722` での貸出内外の比較は、引数上限／`len(s)` 上限の loop と `usize(u8)` 変換で入口の差を示した。診断の一致は `g9e` の原因候補なので、通常本体との同じ操作を `loan_read`／`loan_write` で比較し、mode・scope を保つ共通経路を C に提案する。元デコーダーには CHECK→C17→native→5 fixture 一致の同じ目標を使う。カーソルの差から和を証明する下限は C/M の裁定事項とし、採用済み契約に沿う `assert` と、利用者に証明責務が移る `unchecked` も候補として比較する。 [提言と公開対照](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7865455833)
- **既知の回帰と独立な組合せを測る。** 次の holdout は、Array と loop／Result、Span と関数抽出、更新と失効、複数添字の bounds、失敗時のカーソル維持から、C/R が未知の原本と oracle を固定する。採用後の空 Array の限定 PASS はその1件の計測として残す。各原本の最初の停止と目的の層までの到達を、P の自作正例と分けて集計する。 [採用後の限定測定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7864777807)
- **小さい残件は独立に扱う。** `true`／`false` の実装接続、Array の Deferred 位置の診断文は、小さな別 PR の候補として C に示す。旧い拒否テストを仕様上の拒否・当時未対応・履歴対照に分類する作業は一度きりの棚卸しとして扱う。個々の変更では、影響する既存期待を重点検査に選ぶ。 [小さい残件](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7865455833) · [棚卸しの追記](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7865511063)

### 引渡しと次回の振り返り

Issue では、何が止まり、何を直し、どこまで届いたか、残件と次の判断を先に書く。固定 HEAD・結果・未実行・根拠のリンクを示し、復元や保全に必要な manifest・SHA・inode の詳細は Evidence 側へ置く。認可で必要な照合と Evidence の復元確認は当該手順に従う。ローカルは影響する責務の重点試験、全件は Required CI。次の振り返りでは、初版・再公開前に判別できた所見、同型の再発数、案Aで拾った所見、元原本の到達、修復時間と CI 時間を確認する。 [Development Process §10](https://github.com/wakairo/NewLang_Compiler/blob/main/docs/NewLang_Project_Development_Process.md#10-現在の運用方針) · [Evidence 保存方針](https://github.com/wakairo/NewLang_Compiler/blob/main/docs/NewLang_Evidence_Archive_and_Codex_Cloud_Disk_Policy.md)

## #2316／#2318 の振り返り（2026-12-18 採用）

整数の `read/store/replace` を通常の named helper に抽出し、実 ref の同一性、評価順、caller の旧値と更新後の状態を保った。P の既知正例は strict native **2/7 → 7/7**、負例は指定の拒否と出力保全 **7/7**。独立 R の先行8件は基点 `045f738` で native 正常完了 **3/8**、凍結 oracle 一致 **2/8**、修復候補ではそれぞれ **4/8** と **3/8**。採用 main `8e47a55` の別 holdout は CHECK **2/4**、native と oracle 一致 **1/4**。既知集合の閉包、同じ先行原本の改善、採用後の未知原本の到達は別々に追う。 [P 初版](https://github.com/wakairo/NewLang_Compiler/issues/2316#issuecomment-7826824936) · [C 総括](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7828906151) · [R holdout](https://github.com/wakairo/NewLang_Compiler/issues/2315#issuecomment-7828876305)

### 次の題目は、最初の停止を根本原因で数えて提案する

着手前に分かっていた停止は、名義 sum 宣言と関数署名の standalone Option が各2件、scoped formal の読取りが1件だった。C は関数抽出を選び、P はその契約を閉じた。次は P も、選定前に匿名の停止集計を比較し、頻度の高い入口を掘り下げる。採用後 holdout では sum 宣言と `ARRAY4-FORM-UNSUPPORTED` が各1件、通常 C17 の未対応が1件。提言の「6/12」は前後の別集合・別 pin にまたがる入口の停止件数で、同じ main の到達率には使わない。診断名が同じ行も発生位置を確認する。先行の standalone Option は配列操作に到達する前の型・署名の停止だった。 [先行 R FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2315#issuecomment-7826243547) · [C 選定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7826268214) · [提言](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7830719258)

- **FIRST の題目候補。** 無変更 main の SHA、集合・分母、最初の停止層と診断、根本原因ごとの件数、開ける通常プログラム、有限の実装範囲を並べる。安全性の STOP を優先し、その上で件数が最も多い原因を第一候補にする。件数が並ぶ場合や順位を変える提案では、実用上の波及、依存、安全に閉じる範囲を実測とともに C に示す。次の読み取り候補は §26.1 の sum 宣言入口と、Option の型・値渡し署名。仕様の完結した例も固定 main で測り、断片は補足として扱う。題目の確定と仕様・権限の裁定は C に従う。
- **適格性を型の性質で検討する。** 同じ loan の直接形と named helper 形を比べ、Copy・storable、貸出 mode、有効な place/incarnation、結果の依存、C17 の格納先の生存のうち、実際に必要な条件を示す。bool・struct の直接 loan で先に止まる形は、helper 側だけを広げる計画の根拠にしない。型の性質で共通化できる範囲を採用済み仕様で確認し、未選択の source は C に返す。 [型別の対照](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7830719258)
- **独立性と指標。** P は開示まで holdout 原本・oracle を参照せず、匿名集計を選定に使う。開示済み原本は回帰へ移し、未知のまま測る次の集合は R/C の担当とする。HANDOFF では CHECK、C17、native、oracle 一致、意図した拒否までの到達を分母・pin・未実行とともに記録する。サイクル横断の累計も集合ごとに示す。同じ原本の再試行は新規未知件数に含めない。 [C の測定裁定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7826125468)

### 初版の重点検査に、変更した受理境界と C の寿命を含める

初回 Draft まで **20分38秒**（#2314 は2時間39分36秒）。公開から採用までは **1時間47分27秒**、公開3版・修復2巡、最終 Required 8/8。C が発見した1巡目は、CHECK の pointer 来歴があっても、生成 C の移転先で元 local の格納先が生きている証拠が不足した安全性修復だった。2巡目は、合法な scoped `ref<read,u8>` の C17 発行を旧未対応と期待する既存2件の見落としだった。初回 GCC RED から修復 RELEASE まで26分03秒、最終 HEAD の自然 CI は約46分15秒。 [C 総括](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7828906151) · [寿命修復](https://github.com/wakairo/NewLang_Compiler/issues/2316#issuecomment-7827454329) · [試験修復](https://github.com/wakairo/NewLang_Compiler/issues/2316#issuecomment-7828010776)

- FIRST で今回変わる受理・拒否と、それを期待する既存 CTest を対応づける。CTest 登録から間接 runner、履歴アダプター、同じ機能の旧 unsupported 対照までたどり、初回公開前の重点検査に含める。#2318 では `u8_call_checked_c.integration` と `nested_u8_checked_c.integration` が該当した。採用済み仕様に従って正例へ移し、凍結 runner の bytes は保全し、現行アダプターで実 ref、実値、strict native を確認した。隣接拒否と失敗時の保全も同時に測る。全構成・全件の網羅は Required CI に委ねる。
- 所有・貸出・pointer に触れる変更では、source CHECK の来歴と、生成先の C lexical scope における実格納先の生存を設計時に照合する。生きた外側 local を渡す正例と、ブロックや loan の終了で根拠を失う負例を対にし、後者は C を出す前に拒否して名前付き出力を保全する。
- 公開後の最初の CI RED は原ログと HEAD を確保し、安全性の修復中でも独立に分類できる旧期待・実装回帰・環境要因を早めに C へ共有する。更新のまとめ方は分離した検証結果と RELEASE に従う。次の振り返りでは、FIRST の順位と実際に選んだ題目、同じ固定集合で開いた最初の停止、公開前に拾った既存期待、初回 RED から分類までの時間を確認する。

## #2311／#2314 の振り返り（2026-12-17 採用）

固定9原本の閉包率は、無変更 main の2/9から9/9になった。候補 `8fac7c2` では、正例5件は実値まで、負例3件は指定の拒否と出力保全まで、1件は既定 check の診断付き trap まで確認した。ローカル整数の read と store を既存の貸出・値・Change の検査と C17 経路に合流させ、非終端分岐は実際の loop header と Continue の証拠で扱った。独立 F/R と Required 8/8 を経て公開1版・公開後修正0巡。ACTUAL から Draft 公開まで2時間39分36秒、公開から採用まで38分54秒。振り返りでは、差し戻し件数とあわせて、所見の重大性、公開前後の所要時間、実装の再利用範囲を評価する。 [基点の独立確認](https://github.com/wakairo/NewLang_Compiler/issues/2311#issuecomment-7802447094) · [P HANDOFF](https://github.com/wakairo/NewLang_Compiler/issues/2311#issuecomment-7806567817) · [R FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2312#issuecomment-7806854510) · [C 採用](https://github.com/wakairo/NewLang_Compiler/issues/2311#issuecomment-7807527525)

### 公開前は影響範囲を選び、全件は Required CI で確認する

今回は通常・ASan/LSan・UBSan を各1,560件、同じ候補でローカル確認した。CTest 実行時間は順に21分15秒、1時間23分48秒、27分12秒で、一部は並走した。公開後の GitHub CI では ASan の Heavy・Light A・Light B が並列に走り、起動から37分24秒で揃った。公開前にローカルで全構成を回した判断が CI の開始を遅らせた。通常の一巡で検出した P596 の履歴ハッシュ回帰は、変更対象と既存の固定ハッシュ検査の依存を先に照合できた事例。出力先の再利用と容量枯渇も再実行を招き、最終版では容量起因の9件を同じバイナリで再測定した。 [#2136 の提言](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7825966036) · [ローカル実測と原ログ](https://github.com/wakairo/NewLang_Evidence/tree/387fb893c6281f4b6c511eec82a9e14d15a52cca/p2311-integer-loan-control) · [自然 CI](https://github.com/wakairo/NewLang_Compiler/actions/runs/50056890829)

- **ローカルでは差分とリスクから選ぶ。** FIRST で変更した入口と呼出元、退役経路、間接依存する CTest・履歴ハッシュをたどる。機能の正負、必要な CHECK・owned・C17/native、関連する既存 OOM・rollback・no-clobber を選ぶ。ASan/LSan や UBSan は変更した経路と、そこで検査する寿命・境界・演算を通すセットを選ぶ。広い回帰を先に見る理由があるときは、速い通常構成一つを候補にする。再実行前には既存出力を退避し、作業先と一時領域を分け、空き bytes と inode を確認する。
- **全件と構成差は公開 Draft の Required CI で確認する。** 同じ HEAD の CI へ渡す範囲、ローカルで選んだ試験と理由、実行結果を HANDOFF に記す。全 sanitizer のローカル全件を公開前の既定から外す。個別 RELEASE の指定や CI で再現できないリスクがあれば、その範囲と追加試験の理由を記録する。公開後の通常の回帰修正も開発の一部とし、初回ログを保全して修復 HEAD の関連試験と Required CI で確認する。次の振り返りではローカルと CI の件数・時間・それぞれが最初に拾った所見を記録する。安全性所見の STOP と採用条件は Process と C の RELEASE に従う。 [Development Process §4.1.3](https://github.com/wakairo/NewLang_Compiler/blob/main/docs/NewLang_Project_Development_Process.md#413-v0-compiler-first-の-git-native-証拠管理と安全性中心の-ci-c293--2026-11-08)

### 固定原本の閉包率と、未知の独立原本の到達率

報告には、P が実装前に参照した固定集合の **閉包率** と、実装中に P が見ていない独立 R 原本の **到達率** を別々に記す。#2314 の独立 R は同じ9件を再実測した。未知原本の到達率はこのサイクルでは未測定。次の題目を決める際は、C の裁定に従い、独立 R が採用仕様と能力範囲から既存9原本を参照せずに原本と oracle を固定し、次の実装に着手する前の無変更 main で測る案を優先する。関数境界を含め、配列・ポインタ・直和型も選択済みの範囲に応じて分母に入れる。分母、main の SHA、最初の停止層（source、CHECK、owned、C17、native）・診断を残し、目的の観測を止める一般則を選ぶ根拠にする。採用後の holdout の常設化と採否への扱いは C の裁定に従い、独立原本の開示順と来歴を守る。 [R FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2312#issuecomment-7806854510) · [#2136 の提言](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7825966036)

### 関数抽出と、合成を止める責務の境界

- **関数抽出を FIRST の対照に入れる。** F と採用 main `045f738` の比較では、loan 内の直接 `read(r)` は native まで到達した。`ref<read,usize>` の helper へ抽出した形は CHECK の `LOCAL-READ-PROFILE`、`ref<write,usize>` の store helper は CHECK 通過後の C17 `V1-BACKEND-UNSUPPORTED` で止まった。同じ元 place・mode・loan の寿命・評価順・観測値を保つ inline／helper の組を固定し、最初の停止層を測る。変更した mode や終了した loan を使う負例も置く。 [F FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2313#issuecomment-7806837702) · [採用 main での比較](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7825966036)
- **値の事実の伝播と C17 の経路選択を個別に測る。** `v < u8(200)` の事実を使う直接の加算と、同じ値を有効な loan から read した後の加算を対照にする。採用 main の後者は `INTEGER-ARITHMETIC-PRECISION` で止まった。同じ状態版から読んだ Copy と、別値・書込み後の失効を併せて測る。本体単位で専用経路へ送る `ptr_from_ref`、swap、非スカラ loop は、普通の操作との合成で最初に欠ける証拠または発行資格を調べる。完全に発散する main と Array→Span→element も既知の未対応として残す。未知原本の実測から優先度を提案し、仕様・権限の変更や次の実装の範囲は C の裁定に従う。 [実測と提言](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7825966036) · [採用時の dispatch](https://github.com/wakairo/NewLang_Compiler/blob/045f73826a62e121498523fb2580f7cc6b42ff98/src/ordinary_control_internal.h)

## 証明と照会を統合する実装サイクル（#2300）

#2294 と #2298 で、入口の適格性が独立した値の証明を遮る所見が続いた。C は責務の境界を示す条件が成立したと裁定した。先に解法の主張と照会の境界をレビューし、その反証に対照を使う。[C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2300) · [構造上の指摘](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7793106790)

- **FIRST で解法をレビュー可能にする。** 反証可能な性質を先に置き、発行、来歴と有効区間、到達辺、候補の範囲と費用上限、再検証、保全を短い擬似コードでつなぐ。完全と主張できる有限 source と、判断できないときの拒否を明記する。候補が変わる入力と既存入口の対照で、その主張を実測する。
- **値の照会と各 profile の資格を分ける。** 値の来歴、制御フロー、区間への事実の適用、貸出・所有、C17 の適格性をコードの使用箇所に対応づける。CHECK と C17 は同じ照会の意味を使い、C17 は owned 証拠を再照合する。共通経路に第2の消費者を通し、固定後に独立な兄弟形を production 差分ゼロで評価する。
- **固定した私有候補はコード先行で反証する。** C が案 A を指定した場合は、P 内部の別サブエージェントに候補のコードから責務・根拠・打切りを照合してもらい、所見と対応版を HANDOFF に残す。公開後の F と、P の候補・試験を見ずに FIRST を固定する独立 R の来歴を保持する。

#2300 の対象は既存の減算と除算単独。同じ `usize` carry または不変 Copy の下限が、実初期値と全到達 Continue で閉じる場合に限る。[固定 FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2300#issuecomment-7793544569)

## #2300／#2301 の振り返り（2026-12-17 採用）

選定された単一 `usize` carry の下限を、既存の減算と除算単独が使う共通の値域照会に載せた。CHECK は実初期値と同じ loop の全到達 `Continue` で閉包を確認し、C17 は所有する証拠と値の由来を再照合する。減算専用の CHECK と C17 の下限処理は共通照会に置き換えた。検証した範囲は、既存照会で到達性を判定でき、実後退値が既知定数または同値 Copy の範囲。減算も局所 `assert` もない除算を通し、固定後の第2 slot・比較反転・Copy も production 差分ゼロで通した。C は同じ HEAD で剰余への置換を実測した。[固定 FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2300#issuecomment-7793544569) · [P HANDOFF](https://github.com/wakairo/NewLang_Compiler/issues/2300#issuecomment-7794274190) · [C 比較](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7794625607)

**公開前に拾えた所見。** 案Aのコード先行レビューで、関数本体への所属条件が、すでに適格な公開 source-fragment CHECK の値域照会まで遮っていることを確認した。基点と私有初版を比較し、減算は下限を取得し、除算が未証明で拒否される差を特定した。修復では所属条件を既存の除外照会に置き、共通照会は適格な fragment から使えるようにした。同じ入口で owned 下限とゼロ `Continue` の拒否を再確認した。#2294 で公開後に出た入口と値域の干渉を、今回は公開前に見つけられた。[案Aと再確認](https://github.com/wakairo/NewLang_Evidence/blob/6abf16ab0b57fd19f38852a1470f1c06446f765a/p2300-loop-range-facts/internal-review.md) · [#2294 の指摘](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7764229625)

**公開後の確認と所要時間。** 私有初版に対する production 修復1巡、公開1版、公開後修正0巡。採用 HEAD `f644a30` の production 4パスは +198／−107、全8パスは +375／−110。公開後は独立 F のコード先行審査が PASS、独立 R は固定原本の正例4件と負例2件が予測どおり。既存2件は拒否と出力保全を維持し、診断箇所が演算の前提から後退辺の閉包に移った。ACTUAL（02:58:43 UTC）から採用（04:28:02 UTC）まで1時間29分19秒、公開（03:40:41 UTC）から採用まで47分21秒。R FINAL（04:03:25 UTC）から最後の必須 CI 成功（04:26:45 UTC）まで23分20秒。PR 必須8件、採用済み main `9af43bd` の FULL／PARTIAL も成功。前回 #2298 は公開4版・修復3巡・公開から採用まで3時間18分37秒。実装範囲と待ち時間の条件が異なるため、公開前レビュー単独の時間短縮効果は未測定。[差分](https://github.com/wakairo/NewLang_Compiler/compare/2f55d52a77a15412ea9254783a0d17c20560482f...f644a3091f61eb86aaf3b7a168ba25eb65d6d09d) · [F FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2302#issuecomment-7794632016) · [R FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2299#issuecomment-7794643570) · [採用記録](https://github.com/wakairo/NewLang_Compiler/issues/2300#issuecomment-7795122861) · [main FULL](https://github.com/wakairo/NewLang_Compiler/actions/runs/49975892969) · [main PARTIAL](https://github.com/wakairo/NewLang_Compiler/actions/runs/49975892954)

**次に残す運用。** 共通照会の移行時は、コード先行レビューで旧条件の適用先を読んだ上で、同じ根拠を別の適格な入口へ通す。第2の消費者は第1の消費者による証明の起動を外して測る。固定後は操作か入口を一つずつ替えて、正例・隣接拒否・最初に止まる層を記録する。組合せの試験は、条件同士が干渉し得る箇所に絞る。P1227 は前の実行の生成先との衝突で通常全件の初回セットアップが停止した。原ログを保存し、出力を隔離して同じ tree で通常1,549件、ASan/LSan・UBSan は関連の各20件を確認した。次の全件再実行では、出力先を再利用するテストの生成先を起動前に確認し、既存の証拠を退避してから試験を始める。[初回ログと最終計測](https://github.com/wakairo/NewLang_Evidence/tree/6abf16ab0b57fd19f38852a1470f1c06446f765a/p2300-loop-range-facts)

## #2304 に引き継ぐ設計上の境界

#2301 が統合したのは CHECK と C17 の消費側の区間述語。ループの下限は `NLLoopLowerBound` として外から適用され、由来の照合は `usize`、方向は下限に固定されている。別の整数型、上限、添字へ再利用できるかは未検証。通常 loop の入口にも、入れ子、source loan、`allocated_slice`、ordinary header に関する条件が残る。入口条件と事実の表現は、次に新しい消費者が必要になった際に分けて測る。剰余への置換は同じ演算族での再利用を確認した実測として扱う。[#2301 後の指摘](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7795976421)

#2304 は選定済みの assert を扱う。FIRST では、どの source と評価済み値／memory version が事実を発行できるかと、どの既存 emission plan が実行時の検査を省けるかを別にレビューする。版を固定したら、除算と加減算を二つの既存消費者として確認する。入口や権限の裁定が必要な場合は最初の拒否層を提示する。[#2304 FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2304#issuecomment-7796247842)

## #2304／#2305 の振り返り（2026-12-17 採用）

Minus 0.8 §8.4 の明示 `--contracts=assume` を通常 CLI の CHECK、標準出力、名前付き C17 へ接続した。既定と明示 check の生成 C は一致し、両モードは同じ source 資格と値の証拠を使う。真の入力では除算・加減算の実値を確認し、偽の契約は既定 check で診断付き trap を観測した。初版 `ab1a187` から修復 `9d48de4` への公開2版・修復1巡。最終 `src/` 3パスは +188／−110、全12パスは +435／−134。初回公開 05:41:03 UTC から採用 07:03:47 UTC まで1時間22分44秒。修復版の最後の必須 CI は07:02:13 UTC に成功し、Required 8/8。採用 main `affe22b` で行8が済となり、固定到達表は8/9。埋込 `argc=0` で引数エラーが help に変わった点は、C が非ブロックの互換性留保として記録した。[C FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7798102231) · [C PASS](https://github.com/wakairo/NewLang_Compiler/pull/2305#issuecomment-7798052122) · [採用差分](https://github.com/wakairo/NewLang_Compiler/compare/9af43bdada4a383ad5fa2fbf8f844f91614a3e20...9d48de463a7220e63347696bc581576e067d7063)

### 公開前の検証を変える点

- **変更した共有入口から既存の呼出元をたどる。** 初版の通常82件、ASan/LSan・UBSan 各11件には、終端スロットのない引数配列を渡す既存 OOM 対照が漏れた。Early ASan の P1123 が `argv[argc]` への書込みを検出し、P は旧版の P1208 でも同じ ASan 所見を再現した。修復は呼出元の配列を読み取り専用とし、固定候補の該当 OOM、名前付き出力保全、再試行を各 sanitizer で再測定した。次に CLI や同様の共有入口を変更したら、外部 CLI と内部呼出しを FIRST に列挙し、配列の長さ・変更の可否・境界の引数数を記す。当時は公開前に ASan/LSan と UBSan の全件実行を既定案とした。この既定は #2311 の振り返りで改めた。現行のローカル試験の選定と全件確認の分担は [公開前は影響範囲を選び、全件は Required CI で確認する](#公開前は影響範囲を選び全件は-required-ci-で確認する) を参照する。[初回 HANDOFF](https://github.com/wakairo/NewLang_Compiler/issues/2304#issuecomment-7796499344) · [修復 HANDOFF と原ログ](https://github.com/wakairo/NewLang_Compiler/issues/2304#issuecomment-7797254016)
- **案Aは FIRST の条文と実際の受理条件を一対一で照合する。** 初版の案Aは、算術を含む P を正例と解釈し、check／assume の生成差を確認した。独立 F が調べた既存 CHECK の `assertion_operand_syntax` は、凍結 §8.4 の列挙を越えて加減乗除・剰余を許していた。再利用する判定も読み、条文の許可項目・除外項目を CHECK の入口と再帰条件、必要なら発行側の資格に対応づける。許可される比較・論理・局所 Copy／固定 Copy field と、演算前提を満たしていても P に置けない算術を対にする。入れ子と到達しない短絡右辺を含め、既定・明示 check・明示 assume で CHECK の判定をそろえ、発行拒否は無出力・名前付き出力保全まで見る。条件外の通常算術は別の正例で確認する。[凍結 §8.4](https://github.com/wakairo/NewLang_Compiler/blob/e634cdad8b9e307252f7b80fc28ae222804b8112/docs/reference/NewLang_v0_spec.md#L1323-L1344) · [独立 F 所見](https://github.com/wakairo/NewLang_Compiler/issues/2306#issuecomment-7796603168)

### 独立プログラムの到達を次の判断に使う

独立 R の元 FIRST で目的の層まで届いたのは4件中1件。01 非ゼロ除算と03 別値の負例は字句貸出の CHECK で `LOCAL-LOAN-PROFILE`。03 は目的の拒否理由も未確認だった。02 加減算は CHECK 0、C17 4。採用 main での追加比較は、観測側の IF にある終了しない loop を外すと C17 が通ることを示した。04 は既定 check の診断 trap まで到達した。C の旧 main 比較でも01〜03は同じ層で停止した。R がその後に別途固定した補助対照は、真の入力の実値、既定と明示 check の生成 C 一致、別値の静的拒否を確認した。元 FIRST の到達件数は1/4のまま記録する。行9の元 source の未到達と Array→Span→element の Array4 構文での停止も、別の観測として残す。[元 FIRST の FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7797502347) · [C の基点比較](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7797490936) · [補助 FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7797654233) · [採用後の切り分けと提言](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7798795901)

次の振り返りでは、独立原本ごとに固定 source／oracle、目的の層、旧 main と候補で最初に止まった層・診断、目的の正例または拒否まで届いたかを記録する。同じ分母で到達数と停止理由を比較し、補助対照は別欄に置く。C に題目を提案する際は、何本の原本を止めているかと、その層の一般則を閉じるとどの通常プログラムに効くかを示す。字句貸出、CHECK と C17 の制御の差、Array/Span は候補とし、優先順位と仕様の裁定は C に返す。行数の進捗とは別に、元の通常プログラムが意図した地点まで届いた件数を次のサイクルでも比較する。[提言](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7798795901) · [到達表](https://github.com/wakairo/NewLang_Compiler/issues/2256#issuecomment-7798092722)

## #2297 採用後に記した対策（履歴）

現行仕様と C の固定条件から、初版で満たすべき規則を短く書く。既存の入口・consumer の照合、失敗時の出力・状態保全、独立 R の FIRST を引き続き使う。[Compass](https://github.com/wakairo/NewLang_Compiler/blob/2f55d52a77a15412ea9254783a0d17c20560482f/docs/NewLang_Project_Compass.md)

- **FIRST で証明対象と既存の入口を分けて記録する。** 追跡する値の数・位置、同じ値の不変 Copy、周囲の独立な値、既存 CHECK の受理・拒否、consumer の発行資格をそれぞれ確認する。関係する軸を一つずつ変えた正負を小さな再実行用の試験にする。ループなら、同じ下限のまま補助 slot を足す／追跡位置を移す正例と、別 slot に事実を使う負例、既存の混在 slot の CHECK と C17 の対照を置く。
- **証拠から候補を選ぶ場合は、候補が変わる過程も初版前に試す。** 消費側が必要とする値域、値の発行元、候補の根拠、候補ごとの到達辺と再検証を確認する。下限なら、初期値より弱くて成立する例、途中の候補でだけ閉じる例、到達辺が増えて破れる例を同じ仕組みで測る。候補段数と数値の大きさは別々に変え、打切りの根拠と計算量を確認する。適用できる場合は小さい独立オラクルで結果と最初の拒否層を照合する。
- **事前読みでは、入口と証拠の両方を示す。** 既存入口に影響する私有候補で、適格性を判定する箇所、事実を選ぶ箇所、owned/C17 が再確認する根拠を F の事前読みの観点として C に渡す。経路の確定状況を記録する。初回公開前と各修復後は、先行の正負と既存境界を同じ固定版で再測定する。試験の時間切れは初回の負荷・上限・ログを保存し、同一条件にそろえた再測定を記録する。

次の振り返りでは、初版前に拾えた所見、公開後に初めて出た所見の分類、公開版数・修復巡数、production 差分を記録する。公開から採用までの時間は、修復・独立審査・必須 CI の待ちを追える時刻と一緒に残す。独立な入口条件が値の照会を妨げる所見や、固定試行数が有効な証拠を落とす所見が続いた場合は、該当する責務の境界と根拠を C に示す。

## #2297／#2298 の振り返り（2026-12-16 採用）

選択済み ordinary loop の実初期値と全到達 Continue が保つ一つの `usize` 下限を、同じ carry と不変 Copy の減算に接続した。`LoopControl.ordinary_scalar` を退役し、既存の順序・header 発行・再検証はその責務ごとに保持した。行5が「済」、固定9行は済7／残2。第4版 `9a0afd3` の tree は採用 main `2f55d52` と一致した。[C 採用記録](https://github.com/wakairo/NewLang_Compiler/issues/2297#issuecomment-7771378784) · [到達表](https://github.com/wakairo/NewLang_Compiler/issues/2256#issuecomment-7771381322)

FIRST の13対照では直接／不変 Copy、複数の到達 Continue、到達不能辺、公開 fragment と既存の拒否を測った。初回公開前の全件試験で既存ループ6スイートの診断回帰を検出し、9件を基点の診断に戻した。F の事前読みは私有2版を固定して打診し、承認済みの受け渡し経路が公開時点で未確定だったため、通常の公開後レビューで実施した。[FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2297#issuecomment-7764691646) · [初回 HANDOFF](https://github.com/wakairo/NewLang_Compiler/issues/2297#issuecomment-7766106701)

| 固定版 | 公開後に分かったことと分類 |
| --- | --- |
| 第1版 `691d3ae` | **契約の解釈**。一つの値を追跡する要件を、header 全体が一つの slot である条件にしていた。独立した `usize` の追加だけで、CHECK が下限を使えなかった。[C 修正指示](https://github.com/wakairo/NewLang_Compiler/issues/2297#issuecomment-7766344915) |
| 第1版 `691d3ae` | **独立機能間の干渉**。旧フラグを退役した値域照会の条件が、混在 slot の既存 CHECK の資格まで変えた。実測した `unit` 混在の対象形は基点 3／3、初版 0／4、修復 3／3。F の `u16` 静的対照は基点・初版とも実測 3／3。測定層と契約を分けて確定した。[C 訂正](https://github.com/wakairo/NewLang_Compiler/issues/2297#issuecomment-7766427763) · [第2版の比較](https://github.com/wakairo/NewLang_Compiler/issues/2297#issuecomment-7767746121) |
| 第2版 `2a4562a` | **必要条件の実装漏れ**。実初期値の下限を全後退辺に要求した。初期値 8、実 Continue 3、減算の必要下限 2 で閉包を証明できる例が CHECK 3 になった。[C 比較](https://github.com/wakairo/NewLang_Compiler/issues/2297#issuecomment-7767937427) |
| 第3版 `ee596c6` | **必要条件の実装漏れ**。試した候補が 8、5、2 で、有効な中間の 3 を落とした。この例では弱めると新しい辺が到達する。第4版は各 Continue の値域から有限個の候補を集めてその都度検証し、下限 3 で閉じた。[C 比較](https://github.com/wakairo/NewLang_Compiler/issues/2297#issuecomment-7769642593) · [第4版 HANDOFF](https://github.com/wakairo/NewLang_Compiler/issues/2297#issuecomment-7770361130) |

初版前の試験は既存契約の回帰に効いた。公開後の不足は、契約を保つ別の入力と、証拠が候補を変える入力の両方で現れた。次は入口の試験に加え、証明の選択と再検証も同じ対照で観測する。Bool Break の CHECK 0／発行 4 は C が既存 backend の境界として裁定し、無出力と名前付き出力保全を確認した。[Bool Break の裁定](https://github.com/wakairo/NewLang_Compiler/issues/2297#issuecomment-7768606348)

- **公開4版・修復3巡。** `691d3ae → 2a4562a → ee596c6 → 9a0afd3`。初回公開 09:37:05 から採用 12:55:42 まで **3時間18分37秒**。最終 HANDOFF から必須8件の成功まで 35分41秒、R FINAL の後は 24分47秒の CI 待ち。前回 #2294 は5版・4巡、3時間16分21秒。採用時の `src/` 差分は +515／−43（純増472）、初版は +364／−39。[初版](https://github.com/wakairo/NewLang_Compiler/issues/2297#issuecomment-7766106701) · [採用差分](https://github.com/wakairo/NewLang_Compiler/compare/c6ff814902310d1c22f786c1105f7122059e8738...2f55d52a77a15412ea9254783a0d17c20560482f) · [C の時刻記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7770474504)
- **最終検証と観測条件。** ローカル 1,546/1,546、関連の ASan/LSan・UBSan 各17/17、定数 Continue の小さい独立オラクル108件（受理72・拒否と出力保全36）。R の固定正例2件・負例2件と必須 CI 8/8 を C が確認した。並走時に ASan の P2290 が90秒で時間切れになり、同じ上限の単独比較で旧版31.838秒、修正版33.08秒、出力一致。GitHub でも同試験は39.93秒で通過。原記録を別々に保ち、P の最終 Evidence 6,383件を復元照合して一時物を整理した。[P HANDOFF と証拠](https://github.com/wakairo/NewLang_Compiler/issues/2297#issuecomment-7770361130) · [C PASS](https://github.com/wakairo/NewLang_Compiler/pull/2298#issuecomment-7771344640)

## #2289 採用後の方針と #2290／#2294 の記録（履歴）

#2289 採用後に P が担当する次の production 変更1件で、選択済みの一般則を初版でどこまで扱えたかを振り返る。判断の基準は現行仕様と凍結済みの合格条件。

- **実装前の FIRST** に、規則が必要とする条件と、その条件を保ったまま変えられる形を短く書く。値の同一性・有効性・到達辺など、今回の変更に効く軸を選ぶ。
- **初回公開前** に、無関係な条件を変えても通る正例と、必要な条件を外すと拒否される負例を同じ候補で試す。実装や再検査が個数・形・既知値で分岐する箇所は、どの必要条件に対応しているかを確認する。#2289 であれば、無関係な carry の追加／別の除数と、同じ helper の早期 Return／正常に到達する範囲内・範囲外が対照になる。
- **初回 HANDOFF** に、実測した対照と未達・未検証を残す。完了時（採用または STOP）に下の欄を埋め、対策を続けるか、次に直す点を一行で決める。

### 振り返り記録

| 項目 | #2290／#2294（2026-12-16 完了） |
| --- | --- |
| 対象・初回公開 HEAD | ordinary 整数値保持変換の共通化。初版 `8aa810cb`、採用版 `1ef69eb`、採用 main `c6ff8149`。選択済みの直接算術と不変 let／Copy が同じ型・値の来歴・到達辺を検査する経路へ移り、旧専用判定を退役した。行7は「済」、production 差分は +576／−494。最終ローカル1,537/1,537、R の凍結原本6/6、PR 必須8/8。[P Issue](https://github.com/wakairo/NewLang_Compiler/issues/2290) · [初回 HANDOFF](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7757396993) · [C 完了記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7761097208) |
| 独立審査が初めて試した合法な変形と初版の結果 | R は、範囲外の辺が Return して残りの正常辺が合流する原本05で、不変 Copy の変換が CHECK で拒否されることを実測した。C17/native は未到達。範囲外の辺が実際に到達する06は予測どおり拒否。F は、独立した普通の呼出しの C17 拒否と、無関係な積型を含む assertion 付き `usize→u8` の CHECK 拒否を静的に発見し、P が基点との比較で再現した。[R 初版 FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2292#issuecomment-7757592816) · [F 初版 FINAL](https://github.com/wakairo/NewLang_Compiler/issues/2293#issuecomment-7757596842) · [P の比較実測](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7757754212) |
| 公開版数・実装差し戻し | 審査に渡した固定 HEAD は **5版、公開後の実装修正は4巡**。`8aa810cb → 195ff9f3 → cb87f1d → 2f8d7b4 → 1ef69eb`。前回 #2289 の3版・2回より増えた。初回公開から採用まで3時間16分21秒。最後の必須 CI 成功は最終 HANDOFF から29分13秒後。私有試作での STOP と最終修復時の Clang の試験コード警告も原記録に残した。[C 完了記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7761097208) · [最終 HANDOFF](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7760494836) |
| 初回公開前の検出・次に変えること | FIRST で必要条件に沿う26対照を固定した。直接式／let・Copy、別値・失効、短絡、早期 Return と正常辺、同一反復を測った。選択回帰は私有試作で21/27。P1933 の選択値と別由来の実引数の境界が緩み、旧拒否が C17 発行に変わったため公開を止めた。公開前に P2143 と p11_limits の全件試験の失敗も拾った。次回は、この対照を退役経路が支えていた各入口と既存 consumer の資格へ対応づける。[FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7755941747) · [私有 STOP](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7756392277) · [初回 HANDOFF](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7757396993) |

比較の起点は #2289 の公開3版・実装差し戻し2回。公開前の frontend/C17 全件試験で既存回帰16件を拾い、公開後の独立審査で carry 個数・算術結果の範囲・外側 Copy と、修復版の早期 Return の不足が判明した。 [#2136 の裁定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7728527802) · [#2289 初版の審査](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7735056869) · [#2289 の完了記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7737942836)

### 公開後の4巡から分かったこと

| 確認時の HEAD | 初回前に対照にできた点 |
| --- | --- |
| `8aa810cb` | 旧 widening consumer が要求する実引数の来歴を、資格のない普通の呼出しにも課していた。C の「変換の有無」の指示も広く読めたため、適用範囲を訂正した。積型が共存する assertion の入口と、R の正常合流後の Copy の不足も同時に修復した。[C の訂正](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7757500479) · [C の初版判定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7757521855) |
| `195ff9f3` | 積型が共存すると assertion で得た上限は使えても、同じ値を絞る短絡右辺が範囲照会前に拒否された。実呼出しの早期 Return 再検査では、実引数と無関係な不変リテラルの事実も失った。後者は初版で通った形の後退だった。[C の判定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7758412348) · [3 pin の比較](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7758607967) |
| `cb87f1d` | 普通の固定フィールド書き込み貸出に入るだけで、貸出先と独立な Copy の assertion が範囲照会前に遮られた。貸出と Change の資格を保ち、値の証明を別に照会した。[C の判定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7759241516) |
| `2f8d7b4` | 貸出を回復した修復にも登録済み関数を前提とする判定が残り、関数登録を行わない公開 source-fragment CHECK が後退した。基点／候補を同じ公開 API で測り、同じ字句 Copy の値域証明を復元した。[C の判定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7760049689) · [最終実測](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7760494836) |

## #2294 採用後に記した対策（履歴）

#2294 では、積型を含む短絡右辺、固定フィールド書き込み貸出内、関数登録をしない公開 fragment CHECK で、有効な値域の根拠が範囲照会より前に遮られた。P の対照は退役経路と既存入口を先に対応づけ、同じ値の証明が文脈をまたいで使えるかを試す。初版前の FIRST と全件回帰を活用する。[指摘と提案](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7764229625) · [C の完了記録](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7761097208)

### 固定の対照試験と実装の判断

- FIRST では変更・退役する判定の呼出元をたどり、影響する既存入口と専用 consumer、その契約、基点の到達層を記録する。関係する組を再実行可能な試験にする。今回なら登録済み関数／公開 fragment、貸出内外、assertion／短絡の成立辺／正常合流・早期 Return 後を候補にする。普通の呼出しと専用 consumer には、変換あり／なしと実引数の来歴を組み合わせる。
- 同じ型・評価済みの値・到達辺を保つ正例と、別由来・失効・到達する範囲外の負例を同じ候補で測る。一致を期待するのは各入口が共有する契約。たとえば CLI と公開 fragment は CHECK の受理と結果を照合し、対応する入口では C17/native の実値と評価回数も測る。拒否では最初の失敗層と、その入口が保証する出力・状態の保全を確認する。
- 値域判定は、型、同じ値の来歴、使う地点で有効な事実と到達辺に基づく。登録済み本体の有無などで照会前に判定が変わる箇所は、その条件が意味論または選択済みの契約で必要か確認する。名前解決、貸出や所有、専用 consumer の適格性はそれぞれの操作の契約で判断する。[採用版の変換判定](https://github.com/wakairo/NewLang_Compiler/blob/c6ff814902310d1c22f786c1105f7122059e8738/src/semantic_check.c#L2722-L2798)

### 事前読みと振り返り

- 既存入口への影響が広い置換では、初回公開前の固定私有候補を対象に、F の CODE-FIRST を C に打診する。見る箇所は変更した判定と、その根拠が届く入口。修復で判定や再検査を変えた箇所も次の公開前に照合する。R の FIRST は候補閲覧前に独立して固定する。
- 所見ごとに最初の失敗層と短い根拠を残す。「意味論上必要な条件の漏れ」「既存契約の解釈」「独立な機能間の干渉」「試験・観測」のどれが関わったかを記録する。#2294 の正常合流と早期 Return 再検査は値の事実の再計算も論点だった。次回は初版前の検出、独立審査で初めて出た所見、固定公開版・修復巡数、production 差分を確認する。干渉が反復する箇所は設計改善の候補にする。採否は現行仕様と凍結済みの能力・安全性で判断する。[合流の実測](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7757754212) · [再検査の実測](https://github.com/wakairo/NewLang_Compiler/issues/2290#issuecomment-7758607967) · [C の着手時裁定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7755896898)
- 行5を扱う場合は、初期値と到達可能なすべての `Continue` で同じ header の事実を保てることを先に検証する。既存の責務をその契約で代替できる範囲を実測し、`ordinary_scalar` の退役範囲を判断する。[行5の B 評価](https://github.com/wakairo/NewLang_Compiler/issues/2291#issuecomment-7755975137)
- HANDOFF／STOP を区切りに、P が所有する使い終えた worktree・clone・ビルド生成物を棚卸しする。原証拠は Evidence で復元照合してから不要なローカルコピーを整理し、空き容量と inode を確認する。[ディスク運用方針](https://github.com/wakairo/NewLang_Compiler/blob/c6ff814902310d1c22f786c1105f7122059e8738/docs/NewLang_Evidence_Archive_and_Codex_Cloud_Disk_Policy.md)

## #2476：積型を返す関数の内部エラー（PR #2499、2026-12-24）

- PR #2497（解放のregionの照合、終了コード3と4の区別）は main `19ef2688` に入った。
- `P3-INTERNAL` の原因は2つ。Copyの記録（`copy_body.c`）が対象外の積の束縛まで取り込んでいたことと、封印した結果の値に呼出し側の `retain_integer_proof` が事実を後から足していたこと。
- **封印した後に同じ値をもう一度記録しても、内容が変わらないこと**が要る。`main` の結果はちょうどこの順になる。値の事実を増やすときは、2回記録して同じになるかを見る。
- 1つ直して同じ診断が残ったら、別の原因を疑う。今回は、表示の `error(internal)` と `error(precision)` の違いが手がかりになった。
- 専用の経路の周りは、fieldの数と型、返す型、置き場所の小さな総当たり（約2千形、数秒）で洗える。道具は Evidence の branch `claude/project-thread-90ny58` の `p2476/product-results/`。
- `main` が `u8` などを返すプログラムは、CHECKは受理し、生成は未対応（4）。以前からの制限。

## #2476：確保の選択を続けたときの時間（第10回、2026-12-25）

- PR #2499 の中身は統合版 #2500 で main `5c5ecc33` に入った。旧経路の11件は第11回のサブの候補で、第10回は測定だけ。
- 11件の試作（Evidence `p2476/before-cycle9/owner-exit-probe.patch`）は `5c5ecc33` にもそのまま当たる。ただし同じ関数の中で選択を続けると道が倍々に増え、5つ目で断られる。1つの関数に閉じ込めて呼ぶ形は増えない。先に、解放した所で選択を終わらせる方法を試す。
- 未修正の内部エラー：確保の選択から解放までを関数に入れて `main` から呼ぶと、main で `P3-INTERNAL`（`p2476/choices/helper-internal.nl`）。封印した呼出しの記録（`call_nodes_valid`）と、増えた `main` の記録の食い違いと見ている。

## #2476：閉じ込めた選択の内部エラーと、解放で選択を終える条件（第11回、2026-12-25）

- 上の未修正の内部エラーは `12a9252`（1行）で直した。関数の結果を残す要求は、自分のframeの `result_world` ではなく `retain_entry_world` で一番外側へ出す。`721e414` は、返す確保の選択を道ごとに調べる変更。どちらもCompilerの branch `claude/project-thread-90ny58` で、1本目（#2506）に合わせる。
- **`721e414` がmainに入れば、11件は普通の読み方だけで通る。** 古い入口（`allocated_owner_choice`）を外した版で、確保と解放の順まで同じだった。残る仕事は `p2199/observer.h` が古い生成Cの名前に頼る部分の書き直し。
- 「解放した所で選択を終える」は成り立つ。解放は比べる時機を決めるだけで、終えてよいかは `same_continuation.c` の比較で決める。比べずに終えると、別のノードが解放したノードを指したままの例を誤って受理する。その誤りは、2番目の道だけが危険で、選択が多い例でないと出ない。負例は向きを逆にした版も必ず作る。
- 試作の弱点は、断る例が1秒から9〜16秒に延びること。本実装は試行の上限から決める。patch、道具、結果は Evidence の `p2476/cycle11/`。
- 全CTestを同じビルド先で2周目に流すと、p11xx〜p1260 の26件が `FileExistsError` で落ちる。流す前に、前回の `p1*` の出力先を外へ移す。

## #2476：解放で選択を終える試作の続き（第12回と並行、2026-12-25）

- **第11回の試作のpatchには誤受理の穴がある**（範囲の中の道が16本を超えると、残りを調べずに終える）。使うなら Evidence の `p2476/cycle12/` の版にする。
- 統合の条件の案は「すべての道を最後まで調べ、残る状態が同じと確かめられた時だけまとめる」。表と、試行の上限（候補500）は #2476 の第12回の記録にある。
- 乱数は、この穴を見つけなかった。見つけたのは「最初の回だけ悪い」例を、向きを逆にして、道が16本を超える回数まで続けた手書きの対。打切りのある検査は、上限を超えた所に悪い例を置いて試す。
- 上限で断る経路は、上限の値を変えて流すと欠陥が出る（検査が終わらない例は、50と80で出て、60と100では出なかった）。
- 世界の比較は、値どうしの大小関係を見ない。いまは両方の腕で成り立つ関係だけを使うので安全。道ごとの関係を残す変更を入れる時は、先に比較へ加える。
- mainの未修正の不具合：呼ばれない関数が `Option<HeapArray<u8>>` を受け取ると、生成Cに `nl_heap_array` の定義が無いことがある（`p2476/cycle12/unreached-heap-array.nl`）。

## #2476：旧経路の全体の大きさ（第13回、2026-12-26）

- **「残り11件」は、旧経路の入口4つのうち1つだけを止めて数えた数だった。** 4つとも止めると、旧経路でしかCを書けない `.nl` は165本（`LiveTail` 148、`loan_read_ptr` 14、`unchecked ref_from_ptr` 3）。11件は普通の経路だけで既に通る。経路を消せるかは、呼出し元を全部止めて数える。
- 関係のない関数を足すとCを書けなくなる7本は、`nl_transport_entry` が全関数に決まった役を求めるため。`LiveTail` は DI-042 で Deferred。普通の `struct` に置き換えると5本、`owner_package` を `nl_owner_product_type` まで広げる試しで7本とも通る。
- 普通の経路に足りない機能の一覧と大きさは #2476 の第13回の記録、道具は Evidence の `p2476/cycle13/`。

## #2531：PankからCの関数を呼ぶ試作（第13回と並行、2026-12-26）

- 試作はCompilerの branch `claude/project-thread-90ny58`（a3e7f9f0、基点 fb4fdf46、PRなし）。道具と結果はEvidenceの同じ名前のbranchの `p2531/`。結果は [#2531](https://github.com/wakairo/NewLang_Compiler/issues/2531#issuecomment-8081439179)。
- 3つの題材（z12、z24、269番）で手書きのCは減った。269番の誤りは静的に止まる。mainへ入れるのは、第14回の審査と独立の測定の後。
- 残件：書くだけの範囲の指定（`read` に渡すバッファは初期化されていない）、Cの名前の別名（Cの `read` が組込みを隠す）、`--emit-c17-to` での対応、コンパイラ自身のCTest。
- 第13回の2本と同じ所（`semantic_check.c`、`c17_copy_call_internal.h`）を触っている。合わせるのは第14回。

## #2525：くり返しと腕の証明を、いくつかの関係で同時に行う（第13回、2026-12-26）

- 候補は [PR 2532](https://github.com/wakairo/NewLang_Compiler/pull/2532) 。道具と結果は Evidence の branch `claude/project-thread-31rtar` の `p2525/`（READMEが入口）。
- しくみの芯：証明しながら助けの関係を探し、誤った助けを使った証明は全部やり直す。だめだった関係は、本体の検査ごとに覚えて2度試さない。写し（`P14-CONTINUE-COPY`）と下限（`P14-CONTINUE-RANGE`）の専用のしくみは消した。
- **受理を広げる変更は、検査の時間も乱数で測る**（`p2525/slow.py`）。誤受理0の版に、60秒かかる例が残っていた。
- 入れ子のくり返し（`P14-LOOP-NESTED`）を受理する時は、先に「出口の証明が、ほかのloopの関係を探さない」守りの試験を足す。今は例を作れない。
- 必須CIが緑でも全CTestは落ちうる。候補の報告には全CTestの結果を書く。

## #2524：検査を通った関数を契約どおり使えるようにする（第13回、2026-12-26）

- [PR 2530](https://github.com/wakairo/NewLang_Compiler/pull/2530) の `2fea4de4` は、PR 2532 と合わせて main `926f45df` に採用済み。原因は7つで別々だった。道具は Evidence の branch `claude/project-thread-e26tky` の `p2524/`（READMEが入口）。
- しくみの芯：関数の誤りは、呼出しでなく関数の定義で報告する。`main` の前後の検査は、公開の検査が残した状態を引き継がない。整数の変換も、値どうしの関係で証明する。
- **必須CIと `.nl` の比較が緑でも、全CTestで18件落ちた。** 古い試験は、例をPythonの中で作る。`p2524/shim_newlangc.py` をコンパイラとして渡すと、その例まで比べられる。候補と呼ぶ前に、全CTest（約15分）を流す。
- 「決まった形の `main` でないから断る」ことを期待する古い試験がある。「受理」へ替える時は、1件ごとに仕様の節と、動かして確かめた値を書く。
- 残件：`main` の名前だけを変えると、1,663本のうち209本を `--check` が断る（`MIXED-UNIT-MAIN-PROFILE` 182 ほか）。`source_current_loop` が `tests/p1364/N-extra-main.nl` の呼出しを断る（PR 2532 の後は未確認）。どちらも、決まった形の専用の扱いの整理でまとめて直す。

## #2531：PankからCを呼ぶ形を、mainへ入れる（第14回の1本目、2026-12-26）

- 候補は [PR #2539](https://github.com/wakairo/NewLang_Compiler/pull/2539)（`84e1a7d4`、基点 `926f45df`、draft）。結果は [#2531](https://github.com/wakairo/NewLang_Compiler/issues/2531#issuecomment-8087708191)、道具はEvidenceの branch `claude/project-thread-90ny58` の `p2531/`。
- 反例は、作った人の対だけでは足りない。Fの104例が、実行時に決まる要素を `write` で渡す形でコンパイラの異常終了を見つけた。自分の対は、添字が定数の形しか無かった。
- `extern(c)` の関数には、入力のソースに本体が無い。`function.body` を読む所を足す時は、NULLの場合を書く。
- 警告の少ない生成Cは、入口の形ごとに小さなプログラムで確かめる。未使用の補助は、Clangだけが `-Wunused-function` で知らせる。

## #2533：失敗した後の持ち主を、直和と Option で運ぶ（第14回の2本目、2026-12-26）

- 候補は [PR #2540](https://github.com/wakairo/NewLang_Compiler/pull/2540)（`e653ed9c`、基点 `926f45df`、draft）。結果は [#2533](https://github.com/wakairo/NewLang_Compiler/issues/2533#issuecomment-8087763224)、道具は Evidence の branch `claude/project-thread-31rtar` の `p2533/`。
- 止めていたのは型の受付だけだった。直す前に組合せの表を作ると、断る理由が1か所に集まっていることがすぐ分かり、重さを早く見積もれた。
- 受付を広げると、それまで型で止まっていた位置（貸出し、入れ子、`Allocation` との同居）が開く。選ばない位置の表も、同じ時に作る。
- 残り：くり返しの中からの `return`（`P14-LOOP-PRECISION`）。`break` の値の扱いが §26.26a に無い（Mに確認中）。

## #2476：旧い専用の経路の棚卸し（第14回、2026-12-26、main `926f45df`）

- [結果の表](https://github.com/wakairo/NewLang_Compiler/issues/2476#issuecomment-8088018826) 。道具は Evidence の branch `claude/project-thread-e26tky` の `p2476_cycle14/`（READMEが入口）。
- 入口は4つ。全部止めるとCを書けない `.nl` は165本（書き換えで112、能力不足22、一般の経路の欠陥31）。試験が中で作る物がほかに67本。全試験は110件が落ち、出力器 `nl_checked_c_node` ごと止めると295件。
- **残件（一般の経路の欠陥）：** くり返しの中で、`struct` のfieldを `replace` し、その古い値に名前を付けると、CHECKは通りCで止まるか、CHECKが `P14-LOOP-PRECISION` で断る。最小の形は `one-shape.nl`。旧い経路とも確保とも関係ない。
- 原因を縮める時は、行を消すだけの道具（`ddmin.py`）でまず短くすると早い。`main` に直接書くと別の古い経路で通ることがあるので、関数に出した形でも試す。
- 専用の経路は、この4つのほかにもある（`tests/p2045/two.nl` など3本は、関係のない関数を足すとCHECKが断る）。数えていない。

## #2544：くり返しの中から直和と持ち主を return する（第15回の2本目、2026-12-26）

- 候補は [PR #2551](https://github.com/wakairo/NewLang_Compiler/pull/2551)（`e82029bb`、基点 `3ec29202`、draft）。結果は [#2544](https://github.com/wakairo/NewLang_Compiler/issues/2544#issuecomment-8092426270)、道具は Evidence の branch `claude/project-thread-31rtar` の `p2544/`。

1. **原因は `loop_return_frame` の型の一覧に直和が無かったことだけ。** 関数の境目の合流は、くり返しの外と共通で、直和を前から扱えた。
2. **乱数のくり返しの上限は、引数で渡す。** `usize(0)` のように直接書くと、通らない本体の足し算が別の理由で断られ、本題が見えない。
3. **検査の時間は、定義だけと、具体的な値で呼ぶ場合を分けて測る。** 大きい本体を8回呼ぶ例は6秒かかるが、mainも同じ。
4. **採用。** 統合版 `26e6c8cb`（#2543、#2545、#2546 を含む）が main `56c8f060` に入った。全件のCTestは1,757件で失敗0。[Cの記録](https://github.com/wakairo/NewLang_Compiler/pull/2551)
5. **自分の表は、持ち主を返す前に書く形を混ぜていなかった。** そのため、独立Rが残りを見つけた。くり返しの中で外の `HeapArray` を書き、出口が全部 `return` の時だけ断る（第16回で直す）。返す物だけでなく、返す前にする事も表の軸にする。
6. 残り：上の形、`if` の合流の `caller_copy_change`（`P6-JOIN-PRECISION`）、入れ子のくり返し、持ち主を運ぶくり返しの変数。

## #2543：検査を通ったプログラムがCになるようにする（第15回の1本目、2026-12-26）

- 候補は [PR #2553](https://github.com/wakairo/NewLang_Compiler/pull/2553)（`603628dd`、基点 `3ec29202`、draft）。結果は [#2543](https://github.com/wakairo/NewLang_Compiler/issues/2543#issuecomment-8093567140)、道具は Evidence の branch `claude/project-thread-e26tky` の `p2543/`。
- しくみの芯：専用の経路が断ったら、`main.c` が2回目を「一般の経路だけ」で読む（`NLSemanticContext.ordinary_only`）。今Cになる物は1回目で終わるので、生成Cは動かない。上の節の「一般の経路の欠陥」31本は、これで0本。
- 初めは「くり返しを全部、一般の経路にする」形にして、古い試験が260件落ちた。専用の経路の証拠そのものを見る試験が多い。1回目を残す形なら48件で済んだ。
- 世界を作り直す所（`clear_definition_state`）は、`NLSemanticContext` のmemberを選んで写す。memberを足したら、ここと `nl_sem_clone` の両方に足す。
- 読み直す時は、1回目のメモリ不足を「断った」と取り違えない（入口の式の構文解析で一度漏れ、28件の故障注入の試験が見つけた）。
- 「断る」から「受理」へ変わった古い例は、`tests/p2437/admitted.json` に足すと、CにしてGCCで動かす試験になる。Pythonで作る例は `tests/p2543/ordinary.py`。
- 残件：`mixed H plus T` の51本、`fn main() -> u8` の3本、`contracts=assume` と確保の組合せ。

## #2555：書いてから返す形を、書き方によらず合流させる（第16回の2本目、2026-12-27）

- 候補は [PR #2562](https://github.com/wakairo/NewLang_Compiler/pull/2562)（本体は `36bd5e42`。第16回の統合版 `39cb9c73` は #2563、#2564、#2565 を含む。全件1,776件は失敗0）。main `a5341244` に採用済み。。道具は Evidence の branch `claude/project-thread-31rtar` の `p2555/`。

1. **条件を減らして直した。** 全部の出口が `return` のくり返しは、外の持ち主の値が前と同じことまで求めていた。各 `return` は `source_return` の `end_bindings` で後始末を確かめ終えているので、この条件は要らない。
2. **`if` の合流は、結果の型の一覧に直和が無かった。** `joined_return_type` を2か所で使う。似た3か所目（`returning_field_update`）は、変えても結果が動かないので触っていない。
3. **書く先が直和の時も割れていた。** `has_copy_field_update` が構造体の欄だけを数えていた。Track Fの1例から見つけた。自分の表の「書く先」の軸に直和が無かったので、2,196本が全部通っても見えなかった。
4. **悪い例の表は、対になる正しい例が通ることも確かめる。** 要素の欄の表は、最初の形では正しい例も全部断られ、誤受理0に意味が無かった。
5. **作業環境は、返事を終えると数分で休止し、裏の全件試験も止まる。** 終わるまで手元で待つ。
6. 残り：途中の周で書いた値を添字に使う形、同じ定数が直和に入る時の `return` の形（16本、安全側）、入れ子のくり返し、持ち主を運ぶくり返しの変数。

## #2476：旧い専用の経路の撤去、試験の移行（第16回、2026-12-27）

- 候補は [PR #2564](https://github.com/wakairo/NewLang_Compiler/pull/2564)（`36ddb009`、基点 `56c8f060`、採用は未定）。結果は [#2476](https://github.com/wakairo/NewLang_Compiler/issues/2476#issuecomment-8098703989)、道具と表は Evidence の branch `claude/project-thread-e26tky` の `p2476_cycle16/`。
- もとの依存は 165 → 148。残りは全部 `LiveTail`（仕様に無い、コンパイラだけが知る型）の物で、型の宣言を1行足すと143本が一般の経路で同じ動作になる。

1. **1行の宣言を足すだけで移る、と先に気付けば早かった。** 第14回は1本ずつ書き換える前提で数えていた。
2. **`unchecked` の約束は、値の知識だけでなく権限としても漏れる。** 最初の版では、読んだ値が外の割り算の証明に使われた（Fが発見）。直しながら、`ptr_from_ref` でポインタに戻すと、約束だけで `destroy` まで通ることが分かった。受理を足す時は「この操作の結果から、次に何を作れるか」を全部たどる。
3. **`NLReferenceFacts.assumed` を落とさない。** 参照の事実を新しく作る所は、元の印を引き継ぐ。
4. **試験はClangでも流してから公開する。** GCCだけで確かめ、Clangが既定で出す警告1つで必須CIが落ちた。
5. 撤去そのものは試作だけ。約10,360行が消え、`.nl` で結果が変わるのは `LiveTail` を使う物だけ。結び付いた全CTestは479件で、移せていないのは5件、形は2つ（`Allocation` の持ち主を `Option` に入れる形、`if` の両腕が同じ持ち主を返す形）。この2つが決まるまで消さない。

## #2554：証明の探索の上限（第16回の1本目、2026-12-27）

- 候補は [PR #2565](https://github.com/wakairo/NewLang_Compiler/pull/2565)（`e15912d6`、統合した版 `39cb9c73` として main `a5341244` に入った）。道具は Evidence の branch `claude/project-thread-90ny58` の `p2554/`。

1. **答えを3つに分ける。** 証明ずみ、証明は無い、打切り。打切りは受理に使わない。「無い」は、全部の事実を満たす値の例からも言える。
2. **1つの事実が決まらないだけで、全部を打切りにしない。** 最初の版は、割り算を含む正しい関数を断った（Fが発見）。決まらなかった事実を別に覚え、「矛盾は無い」と言う時だけ足して探し直す。
3. **公開の集合17,590本では、この後退が1本も見えなかった。** 割り算、余り、腕の合流、くり返しを混ぜた乱数（`divjoin.py`）で見える。それでもTの乱数では、mainの受理11,646本中4本を失う。どれも実際には通らない腕の中で、#2538 の宿題。
4. 2の足して探し直す所には、外すと見つける試験がまだ無い。

## #2557：適合の残り（第16回、2026-12-27）

- 候補は [PR #2566](https://github.com/wakairo/NewLang_Compiler/pull/2566)（`3a81021b`、基点 `a5341244`、draft、第17回の1本目の候補、審査前）。A1を含む。結果と見積もりは [#2557](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8100549217)。

1. **診断の番号を変えると、古い試験が落ちる。** 文だけを良くし、番号は残す。
2. **関係しそうな試験を選ぶだけでは、1で落ちる物が見えなかった。** `rollback` を除く全部の1,599件は、手元で約10分。最初から流す方が早い。
3. **Clangのビルドを先に通す。** GCCでは出ない初期化の警告が1つあり、CIで落ちる所だった。
4. **`same_observation` は何度も呼ばれる。** ここに確かめを1つ足したら、範囲の問いの仕事が2倍になった。`p2277_shared_bool_work.unit` が見つける。
5. **名前を予約すると、乱数の生成器の `u{番号}` も当たる。** 番号が8や16になった時だけ落ちるので、`.nl` を探すだけでは見えない（`p2429/nodes.py`）。
6. 残り：R10、R8、`consume_array`、R3。

## #2567（イ）：呼出しごとの再検査と、世界の写し（第17回、2026-12-27）

道具と内わけは Evidence の branch `claude/project-thread-31rtar` の `p2567/`。採用は、統合版1へのCの判断による。

1. **線を時間だけで引かない。** 数の上限を上げると、約1,000行の例は時間（2倍）よりメモリ（7倍）で先に外れた。測るのは、検査だけでなくCを書き終えるまで。
2. **「何回写すか」より「何のために写すか」で分ける。** 後で照合するだけの写しは、同じ部分を1つだけ持てば、照合を弱めずに減らせた。書き換える写しは、表を直接読み書きする所が約1,800か所あり、同じ直し方は使えない。
3. **着手の前の内わけの表が効いた。** 初めの予想（本体の再検査の回数）ではなく、写しの大きさが原因だった。答えの使い回しは、測ると決め手にならなかった。
4. **同じ比較を何か所にも書くと、欄を足した時に全部が抜ける。** `assumed` は4つの比較のどれにも無く、誤受理になった。比較を1つにし、記録の大きさが変わったら組み立てが止まるようにした。
5. 内部の形に頼る古い試験は、`newlangc` だけのビルドでは壊れたと分からない。全部のtargetの組み立てを、比較より先に1度流す。

## #2567：呼出しを要約で検査する測定（第18回、2026-12-27）

結果は [#2567](https://github.com/wakairo/NewLang_Compiler/issues/2567#issuecomment-8121424437)、道具は Evidence の branch `claude/project-thread-90ny58` の `p2567/summary/`。

1. **先に「やめたら何本落ちるか」を測る。** 要約だけにしても、今通る公開の7,649本中7,614本が残った。落ちた理由は1つに絞れ、次に作る順が数で決まった。
2. **受理が増えた時は、まず道具を疑う。** 途中の道で作った要約を残す誤りで、断るべき50本が通った。
3. 残りの大きい未確認は、Cを定義の検査の証拠から書けるか。

## #2567：定義の検査だけからCを作る実験（第19回、2026-12-28）

結果は [#2567](https://github.com/wakairo/NewLang_Compiler/issues/2567#issuecomment-8125590226)、道具は Evidence の branch `claude/project-thread-e26tky` の `cycle19_defc/`。上の節の「残りの大きい未確認」への答え：書ける。

1. **今ある入口を使うと、大きな設計の問いが安く測れた。** Cからの入口（引数の型しか知らない呼出し）が定義の条件とほぼ同じなので、出力器を直さずに比べられた。
2. **「同じ」は、まず本文で見る。** 変数の番号を範囲ごとに付け直すと、45,447個のうち残る違いは証明ずみの計算の書き方だけになった。動かすのは、その残りだけで足りた。
3. **比べる道具が違いを見落とさないことを、わざとの変更で先に確かめる。**
4. 題材を変えると割合が変わる。要約だけの受理は、前の7,649本では失う物が0、機能を3つ組み合わせた集合を足すと5%を失った。

## 第22回の追補 — #2557 の局所 `ptr`

- 統合候補は `9ffe9e0f87f94a2bcde508070204bd481ef2001e`（tree `74ed0e308031ed0bd89fd5878dd88596ce5eb7bf`）。#2626 採用後の main `7fcdefc393f3ddc76bc125aaade49e68fec38e52` に固定候補 `c222b1a9` を適用した。PR #2627 は公開済みの draft で、通常 CI 中、main 未採用。F への RELEASE は発行済み。 [PR #2627](https://github.com/wakairo/NewLang_Compiler/pull/2627) [F RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2625#issuecomment-8174408628)
- GCC 14.2 Debug＋LLVM 23.1.3 は標準の初回 1,472/1,472、T991 は 2/2 成功。`p2596_ways` は既定90秒のまま45.92秒で通過した。初回ログを保全し、別の HTTPS clone で9ファイルの SHA-256、全1,472個票、コンソールとCTest詳細の原本とのバイト一致を確認した。 [全件と初回ログ](https://github.com/wakairo/NewLang_Evidence/tree/8cf79637f09397f968314171911605b38f5f9637/cycle22/p-conformance-pointer-slot/integrated-validation/debug-llvm-full) [T991](https://github.com/wakairo/NewLang_Evidence/tree/6dbb3a176aed61a56397887c81bf4acf39cb4c31/cycle22/p-conformance-pointer-slot/integrated-validation/debug-llvm-start)
- 性能試作 `d6df8a71` は C 生成の短縮が再現せず、統合保留。`c222` と `d6df` の履歴は Evidence の専用保存ブランチに保全し、公開基点から両コミットとツリーを復元確認済み。 [性能比較](https://github.com/wakairo/NewLang_Evidence/tree/85f34aa9adce0e4339f4fe9ebfe896e2a094e0e3/cycle22/p-conformance-pointer-slot/performance) [履歴復元](https://github.com/wakairo/NewLang_Evidence/tree/1dcf08f26a747d4bb77c49d4fb1a3b22a94ab6bd/cycle22/p-conformance-pointer-slot/candidate-recovery)

## 第23回の追補 — #2557 の所有者入り積と §18.1c

- #2627 採用後の基点 `ec0fd296e54facaf55a935917cab30123d6b3306` に対し、所有者入り積の候補 `9cc52509475185167dea8986523363d4924ee494`（tree `becd11029dbb03d1d0332a0e72ff0540a72af6a4`）を固定し、Cの審査へ渡した。12入力のCHECK/C17が一致し、基線1受理・11拒否から候補3受理・9拒否。候補の厳格GCC/Clang native 18/18、焦点CTest 6/6。LLVM Debug全件は保留。 [固定差分・初回ログ・復元記録](https://github.com/wakairo/NewLang_Evidence/tree/9f2c920ea8ce630b3a23754aab1e38b920bbcfb9/cycle23/p-conformance/owner-loop)
- 元の実 `LifetimeDomain` の値IDだけを保持し、再検査時にCopyメンバーを新しい値IDへ替える。最初の試作は第2周の無防備な `+1` を受理した。固定版は `USIZE-ADDITION-PRECISION` で両入口拒否し、名前付き出力も保持。全ての続行・正常退出で外側のframe、同じDomainの移転、旧積の終了を照合する。恒久試験は2正例・5拒否。 [初回の誤受理と修正後の比較](https://github.com/wakairo/NewLang_Evidence/tree/9f2c920ea8ce630b3a23754aab1e38b920bbcfb9/cycle23/p-conformance/owner-loop)
- §18.1cの原本とhelperなしの同じ`Holding`は `SUM-PAYLOAD-PROFILE`。Domain単独のpayload対照は型完成まで通り、全体のwrite ref formalは `P8-SIGNATURE-PRECISION`、局所whole sumの `loan_write` は `LOCAL-LOAN-PROFILE`。Copy型 `deposit` は厳格GCC/Clang native通過。仕様原本は未達。次は型完成・保管先のwrite・実旧値の責務を端から端まで照合する。 [固定境界の記録](https://github.com/wakairo/NewLang_Evidence/tree/d3bf6dad4b3cae5b0b43736d0636dfe54ee3bfa2/cycle23/p-conformance/holding)
- **#2630の防御修正。** 旧 `9cc52509` は同じDomainを返す `Break` で通常のraw内容の合流を飛ばしていたためHOLD。修正版 `d44b12dc478a2da18b26a1feef0896c7d3ff7700`（tree `5a70eb0e8f7b766156bc9dc3620122052b460ed2`）は共通の `join_copy_changes`／`nl_raw_join` を通し、全正常退出に共通する内容を反映してから積を移転する。Breakでバイト7を書き、退出後に読む正例は旧版で `P4-UNSPECIFIED-READ`、修正版はCHECK/C17受理・厳格GCC/Clang native 6/6。局所CTest 19/19、恒久試験は3正例・5拒否。Cが再審査を担当。 [#2630](https://github.com/wakairo/NewLang_Compiler/pull/2630) [初回・修正後・復元の証拠](https://github.com/wakairo/NewLang_Evidence/tree/8a626630d88b887a6805ba2722a5a1b5e757cef2/cycle23/p-conformance/owner-raw-break)

## 第24回 §18.1c の適合追補（Track P）

公開基点 `a7d6f11abb83f458a0806242932b3217d4a47478` の原本は `SUM-PAYLOAD-PROFILE`。試作 `72ec105a3d4ac9e8fad212e4b8f8657e26e87c8c`、tree `9f10cce2529ec1a82795d68e68ed24046f640466` は、型完成、条文の `deposit` 定義、二つの実ownerを持つ同一variantの置換まで CHECK/C17 を通した。実旧値のキー17、保管先の現在値のキー23、0/1/2件の確保と解放順を別々に確認。exact helper・字句 `replace`・名称変更の3形で72 native、選択8登録が成功。read、旧値放棄・二重消費、ref 逃避、Domain 不一致などは両入口で拒否し記名出力を保全。初回の型構文の取り違えによる終了シグナル11と修正、補助CLIを組み直した CTest 再実行、5差分とbundleの復元を保存した。 [固定 Evidence](https://github.com/wakairo/NewLang_Evidence/tree/71d745b55da9f15de6751582d91b513c6cdfbfcd/cycle24/p-holding)

完全原本では `empty_or_end(Holding)` の独立検査が `P8-SIGNATURE-PRECISION`。字句対照には `Empty` の非到達 `Held` 腕での `P5-AGGREGATE-VALUE-UNSUPPORTED` が残る。元の実発行に依存しないvariant別の定義検査と、実callでの元の権限の照合が必要。原本適合とCompiler採用は保留。ループの助言対照は39件で基線と試作の判定・先頭診断差0。次の積増分は独立したCopy counterと、同じ実ptr・Allocation・Domainの組を同一worldで再束縛する順。合流、raw join、退出の条件を維持する。

## 第24回の追補 — #2596 の所有者を返す直和の要約

- 基点は `a7d6f11abb83f458a0806242932b3217d4a47478`。生産差分 `85d3a07ed1b72ca11b9700001b1304a83a9fa6f9`、回帰込み `c8dc410675ef0ccb3271354aa69a1318f3dde0fb`（tree `46b7fa25b8ef497629eaa824f378740807d9f43e`）。公開ref `cycle24/p-summary-owner-sum`、GCC14.2 Release通常CLI `e052e720a2f7dfb58ed74e72872666ed47aaff4b4bbacb9a6f441f321c9514ae`。 [Draft #2632](https://github.com/wakairo/NewLang_Compiler/pull/2632)
- 普通のowned sumの型とpayloadを既存の結果型範囲で照合し、実variantが持つ責務を移す。差替えの両版で解放と現在長ガードは要約だけで通る。旧長さを使う形は本体が必要で、同一領域版だけ通常で通る。短い新領域版は `SPAN-ELEMENT-BOUNDS`。交換の中継に `Exchange(p.data)`、外部writeの中継に `Change(buf[])` が残る。実refの別名、貸出し、Cの3呼出しと確保失敗を照合した。 [差替えとC対照](https://github.com/wakairo/NewLang_Evidence/tree/21a5384f0f6f77146ab573cf5ac21be743325583/cycle24/track-p)
- 同じ550原本の通常入口は421受理、129拒否、先頭診断差0。本体なしは331→398/421、うち第21回0→15/20、呼ぶ定義の本体要161→46/1,649、対象外0。強制本体の別比較では419/550受理。S30は加算精度、V07は資源上限で止まり、通常／強制本体の合計user 17.208／310.269秒、最大RSS 78,812／1,441,188 KiB。 [個票と復元手順](https://github.com/wakairo/NewLang_Evidence/tree/21a5384f0f6f77146ab573cf5ac21be743325583/cycle24/track-p/measurement)
- 追跡3,021件を照合。GCC14.2 Release焦点18登録、Clang23.1.3 Debug ASan焦点4登録が通過。固定G07・V07・S30原本の24 nativeと恒久回帰の通常・サニタイザ336 nativeは一致。B19は `FIELD-STALE-BASE`。compiler確保失敗875箇所と記名出力3故障の保全・回復を確認。新しいHTTPS cloneで101ファイル、3組の生個票、5表、原本の生成C3本を照合した。 [固定Evidence](https://github.com/wakairo/NewLang_Evidence/tree/21a5384f0f6f77146ab573cf5ac21be743325583/cycle24/track-p)

## 第24回 §§27.5–6 のループ適合追補（Track P）

独立Copy counterと同じ実rootのptr・Allocation・Domainの組を、共通の後退辺frameに渡す限定候補 `7a11122e321a6ed8373ad5b79b982cbb5d1f960c`、tree `861bccd6e8197e08a99f7b7752fb24f8f2f7790d`。通常の外側束縛・配置・scope・occurrence・raw包含、Breakのraw合流とReturnの退出検査を維持。元rootのキーと解放順、Breakのraw書込み、確保成功とOOMを含むGCC14/Clang23の80 native。正例3・負例3を `p2557_owner_continue.integration` に登録し、選択5登録とClang ASan+UBSanを確認。助言39件の差は選択した2形の受理。異なる元owner、未初期化raw読取り、2周目overflowは拒否・記名出力保全。 [Compiler公開ref](https://github.com/wakairo/NewLang_Compiler/tree/cycle24/p-loop-owner)

七形の表では、owner slot交換と同じ二fieldのowner積の制限が残り、nestedとHeapArrayのloop引数はDeferred。名義owner直和のloopは公開候補で `P3-INTERNAL` が残る。基線だけに適用する別の診断試作は受理域を変えず `P14-LOOP-PRECISION` を返す。§18.1c完全原本の `empty_or_end` と採用審査は引き続き保留。 [固定 Evidence](https://github.com/wakairo/NewLang_Evidence/tree/6d2467b53e80cd70fa8850dc3e79216e427344bb/cycle24/p-loop)

#2634 の公開ref最新 `74f20dedfe5d509eaeb530d7e25834e04cced3ff`、tree `89b64c8cf0451df408c07c654a4be45fe4445ec4` は上の公開ref初版から台帳だけを6追記。固定Releaseの通常C17入口で追跡3,023件が一致した。owner直和の独立診断は既存の受理対照3形の生成Cを基線とバイト照合し、助言39件の判定・先頭診断差0。 [#2634](https://github.com/wakairo/NewLang_Compiler/pull/2634)

## 第25回 #2557 所有者直和ループの診断

通常ループの `Continue` で所有者を含む直和を運ぶ3形は、基点 `50d290adcf5f10e3f7ff2edcc987322e85f63063` の `P3-INTERNAL` から `P14-LOOP-PRECISION` へ変わった。CHECKとC17の終了値3、記名出力、対照の生成Cを維持し、41形の両入口と追跡台帳3,030件を確認。焦点回帰はGCC14.2通常構成とClang23.1.3 ASan+UBSanで成功した。候補 `4dac60902390753b7f849ae7de9b5469df0d7411` は main `34a0c9efbb37f42fcb3c612f00dcac343d179876` に採用済みで、treeは双方 `7d7e0994218edb8cb1ee31578cef103c4e50c35b`。 [PR #2637](https://github.com/wakairo/NewLang_Compiler/pull/2637)

初回の拒否、通常CLIの比較、回帰出力の369ファイル・261,334 bytesを記録し、GitHubからの新規cloneで全path・size・SHA-256を照合した。所有者ループの受理一般化は別作業で検証中。 [証拠](https://github.com/wakairo/NewLang_Evidence/tree/85d2ab918f4f93eabc41d53d5026bf62143d2f4c/cycle25/p-owner-loops/diagnostic) [復元記録](https://github.com/wakairo/NewLang_Evidence/blob/2054b03c5e6f27e2189162b91c69743bcf339bbc/cycle25/p-owner-loops/receipts/diagnostic.md)

## 第25回 §18.1c の六操作

実main `34a0c9efbb37f42fcb3c612f00dcac343d179876` 上の私有候補 `be91af3887145abbb8812c8962ead4fdf05cb8e3`、tree `257452e65fa1874c8b3232084af5c0d949f557cd`。GCC14.2 Release＋LLVM23.1.3 構成の通常CLI SHA-256 は `a696e337b110c938c6ae7d9c695ab4be8c1b88ba3b7c0412f3ac54911a3f6765`。変更していないNodeとLetterの六操作原本を含む11形がCHECKとnamed C17を通過した。GCC／Clang、strict C17、O0／O2、通常とASan＋UBSanで144実行を確認した。両原本は成功時に2確保・2解放、初回失敗時に解放0、二回目失敗時に初回の実領域だけ解放。元のAllocation／Domain取り違え、消費漏れ、借用中の移転、二重移転など8拒否と別範囲1拒否が両入口で一致し、named出力を保全した。GitHubの新規cloneで34個のmanifest対象と展開後444生ファイルを照合済み。 [固定候補の証拠](https://github.com/wakairo/NewLang_Evidence/tree/75b4d0f1567b0f80cda49c8cf6cac0bc25c5b2c0/cycle25/p-holding/candidate)

独立定義はformalのvariantを別々に検査する。payloadのptr、Allocation、LifetimeDomainの相対位置を実callで元のroot/incarnation・全BackingRegion・governing Domainへ対応させ、到達する正常辺とReturnのEndRoot、backing解放、Domain終了を個別に確認する。保管helperは一回のwhole `replace` の実旧値を返す。通常の実本体検査は継続する。最初の `fa82552e` はCHECKとC17を通過した後、共有C本体にHeldの腕が無く、二確保後・解放前にSIGABRT。修正は生成Cをそれぞれの実callのchecked bodyに結び、転送callerにも対応を保持した。 [停止ログと修復前後](https://github.com/wakairo/NewLang_Evidence/tree/e5aaa8466d3f5aec55a9feb1428949e487ff5f51/cycle25/p-holding)

対応範囲は、一つの所有payload variantを持つ直和、既知variantの単一by-value formalからのwhole consuming match、及び既存の字句loanの一回のwhole置換。MのDomain単独 `sealed_carry` は独立定義 `finish_permit` で `P8-SIGNATURE-PRECISION`、ループ到達前。公開前のLLVMつき全1,478登録と追跡3,034の照合を進行中。Compiler公開・独立F・採否はTrack Cの裁定待ち。

同じ `be91af38` の焦点20/20、追跡3,034/3,034は完了・復元済み。全件は固定統合版へ集約するため、個別の全件用ビルドを14:11:37 UTCに停止した。19%の旧fixtureコンパイル時点で、CTestは1,478登録のうち0件実行。終了値130と稼働子0、元CLIのSHA-256一致を確認した。 [焦点と台帳](https://github.com/wakairo/NewLang_Evidence/tree/cb2d4833a1d09e23c64026d73da307f464d92e51/cycle25/p-holding/verification) [停止時の生ログ](https://github.com/wakairo/NewLang_Evidence/tree/2d227419f424260a8f5701c5f8fc555deeceba1e/cycle25/p-holding/full-stopped)

Domain単独payloadの `sealed_carry` は、定義だけに縮めても署名P8。字句matchとDomain直接helperは両入口0、governed live rootを残した直接helperは両入口 `P3-GOVERNED-ROOTS-LIVE`。署名に加えてactual側の `nl_sum_authority` による入口制限がある。§14.5–6、§18.1a、§26.1の範囲で、単一Domain payloadの既知variant・実Domainの終端条件・正常退出を別に検査できる。 [小対照と実装境界](https://github.com/wakairo/NewLang_Evidence/tree/0d52075335aa09a3932968d831a095f21fa9dfc0/cycle25/p-holding/sealed-layers)

続く隔離試作は統合 `742668898a69d4c5585dc1b0699d39205e58dd68` を基点に、私有 `62579767682412fb63c3e4912f48a91f7ca76f9f`（tree `88cf4b584ed2bf7ee9365674dfe9d81e156c21e2`）で固定。無変更 `sealed_carry`、両実variant、外側／腕内の明示Return、EndRoot後の終端、既存のP1対照を含む8正例が両入口0。6拒否と記名出力保全、strict GCC/Clang＋ASan/UBSanの合計120 native、既存holding/owner_continueの2回帰を確認した。最初の腕内ReturnはCHECK後にC17 exit4。選択腕の状態を再検査する際、腕が既に投影したReturnを親の退出集合に再登録しない既存経路を使って修正した。試作の固定履歴と生ログはprivate保全し、公開と採否はTrack Cの裁定。

## 第25回 統合候補 #2639 の手元全登録と追試

Draftは `8ce1245d4bde66eb0f67b6356e0fd9084cb27ef7`、tree `a59fcd11878d13bbe503890a15dd67ce988b3f01`。所有者積のスロットと実権限field、既知の所有直和の無変更移転、通常の外側frameとraw合流、§18.1cの保管・終端、型つき `HeapArray<byte>` の要約を統合した。Mの `two_scopes` と `refresh_gauge` は原本を通過。独立定義の `sealed_carry` は別候補で検証中。公開後の必須確認は `ci-full` を起動済み。 [Draft PR #2639](https://github.com/wakairo/NewLang_Compiler/pull/2639)

GCC14.2 Debug＋LLVM23.1.3で、コンパイラ本体が同一の `5b3cf74379ea56629636b482c17b61c1b7c23cbb` は全1,478件を実行。既定台帳3,041/3,041、CTest 1,476成功。失敗したp1968とp2524は先頭診断と終了値を保ち、追加の助言noteが旧stderr期待との差だった。試験と運用文だけを調整した同一treeの審査版 `5bca166c4cddc64d53c780bc1cdaad7722109ae0` で該当2件が成功し、固定CLI SHA-256 `5a6526516c4bdab285b9271de0ab265b623394dac81584685d1362c295492cab`、source fingerprint、全登録の一致を確認した。 [初回全登録と追試の証拠](https://github.com/wakairo/NewLang_Evidence/tree/86020479b4e4d5010d3ec5e043a8c7c6f68411d5/cycle25/p-owner-loops/integrated-diagnostic-transition)

初回の台帳受付失敗から最新の追試まで35ファイル・1,700,330 bytesを保存し、GitHubから別cloneで全path・実サイズ・SHA-256を照合した。 [復元記録](https://github.com/wakairo/NewLang_Evidence/blob/58b6369092defcfb176884178c69669c3107eb38/cycle25/p-owner-loops/receipts/integrated-diagnostic-transition.md)

## 第25回 Domain終端統合候補の手元全登録

`b9575be3a15a33a664e8d3190246cafc4bed8dac`、tree `2f29711e9723bf1a2e4b0af645adb8c1f7ed0f9e`。GCC14.2 Debug＋LLVM23.1.3の全ターゲットと既定台帳3,041/3,041が成功。標準CTestの初回は1,478件を完走し、1,467成功、旧出力ディレクトリ衝突10件、`p2011`の既定90秒での時間切れ1件。実衝突した旧ディレクトリの退避後、同じ固定CLIと登録で10/10が成功した。時間切れの1件は既定90秒のまま1 workerで47.21秒で成功した。初回と各再試験の登録IDを照合し、全1,478件に成功を確認した。 [固定CLI・初回・再試験](https://github.com/wakairo/NewLang_Evidence/tree/1cb72b66d233082b979235f40338f768f4442156/cycle25/p-owner-loops/domain-terminal-full)

別HTTPS取得から57ファイル・4,123,648 bytes、旧出力10ディレクトリの1,221ファイル、固定CLIの展開後SHA-256と実行を照合済み。公開CIと採否の管理はTrack C。 [復元記録](https://github.com/wakairo/NewLang_Evidence/blob/7eeec96c81940c1e63c19750eb0ed23cd74e4669/cycle25/p-owner-loops/receipts/domain-terminal-full.md)

## 第26回 所有者直和の固定単位

基点 `569d7452c85284e4d437b567eda9417f9938abb8`。e2初回両入口は非実行 Spare の `P3-DEAD-DOMAIN`。`514662c1daf5ce309918a26ef9721a30b50a9631` / tree `283e168dc0f28d1de2c2c3af06086ea1327aab18` は未進入の型付き束縛を消費し、実IDのある領域を従来条件で終了。e2/e3/relayと実Spareの32 native、実借用・governed root・未消費や重複など6拒否、指定済み出力の保全を確認。 [最初の停止と固定対照](https://github.com/wakairo/NewLang_Evidence/tree/a3d3960e779c0cfe69cd9d8ae6ccf6c714ce9010/cycle26/p-owner-sums/e2)

`700879a5cc5bc7e29bf934cb0bfacddb21752272` / tree `3927524edbc0f3d83b6635cad12521dabb6d8a8e` は追加 Copy/owner payload と具体 owner の包み返し。型は実 tag から選び、Copy と空の variant に権限を生じさせない。原本01/03とc_fill/d_wrap、実追加variant、異型・異なるfield順の計152 native。型判定と C17 の追跡3,041件、9拒否を確認。Track C の Draft #2644 はこの単位。 [固定測定と試験](https://github.com/wakairo/NewLang_Evidence/tree/0bf2e309fed63485c85f7cd78d74831a24971030/cycle26/p-owner-sums/variants)

`37096d6821f6da7cb59c99427086097473a06133` / tree `b8b89c30bfd227402cf207972662e9dc6ec992fb` は受取拒否の原本11、実条件が既知の両辺と明示Returnを通過。条件の実値とptr/A/Domainの同一性をC17個体で照合。全体の経路試行が選んだ一世界の値を実行用の条件に採らない。88 native、3,041追跡、6拒否。未確定boolの原本13はP13、inline MATCHの実false対照は未進入payloadで精度拒否、09/10は確保の条件付きjoinで未達。09の別CHECK試作 `042f5a37` は CHECK 0、条件別のcaller証拠が揃わず C17 4。 [固定原本・試作・復元対象](https://github.com/wakairo/NewLang_Evidence/tree/45819b5ef393a395634ea806db0b253219b6817e/cycle26/p-owner-sums/conditional)

各資料を別HTTPS cloneで照合済み。owner型の `--audit-summaries` は `answered:false`。本文がない場合は実Tagの前提、各Tagで残る又は終了する元資源、相対的な領域/Domainと貸出し、終了と解放を別に明示して実引数に照合する方式が必要。現行のC宣言でowner権限は発行しない。09は単一の実確保から返るownerと空に範囲を限り、C17と実行の比較を継続。公開と全件の裁定はC。

## 第26回 実確保からの戻り直和

`cbb8e8b079eebb548131360d2cd2d3d093bbd01b` / tree `a939cc7b25f6de8f31a3fa491b1b1666b03edf02` / 親 `37096d6821f6da7cb59c99427086097473a06133`。審査用 `cycle26/review-fallible-owner` をCと照合。09の元ソースを通常 CHECK、指定先 C17、GCC/Clang O0/O2 と両 sanitizer で確認。成功は1バイトの確保と一回の解放、失敗は確保無し。ラッパー、直接の通話引数、let、追加tag、元の外側owner、逐次2回と既知Vacantを含む128 native。既知条件の原本11と対照を同じ頭で88再確認、計216 native。8拒否の指定済み出力、GCC/Clang holding、GCC p2468、追跡3,041件を確認。 [公開審査ref](https://github.com/wakairo/NewLang_Compiler/tree/cycle26/review-fallible-owner) [固定測定](https://github.com/wakairo/NewLang_Evidence/tree/5d73796df8ce6bd8738a1513bed0a5369e43b23d/cycle26/p-owner-sums/factory)

成功腕の元grantから新しいroot・Allocation・Domainの一組だけを戻り値が運ぶ。空の腕の比較世界へ投影した後に外側を照合し、終端の実tagの両方で元の責務を確認。C17は既存のtag付きunion、発行済みの実確保、callを越えた同一payloadを照合。未確定の値を二つ同時に保持する10、未確定boolの13、独立に検査済みの終端に通さず直接 MATCH で消費する派生が残る。 [直接 MATCH の精度境界](https://github.com/wakairo/NewLang_Evidence/tree/fc2889bee028de0664c488aca4fd2851920138db/cycle26/p-owner-sums/inline-boundary)

現行の09と11は本体を使って実行できる。`--audit-summaries` のowner callerは `answered:false`。§34.8で将来本体なしへ移すためには、どの実入口の条件とtagが元領域、Domain、貸出し、終了または保全を与えたかの記録を、実引数と検証できる形で運ぶ必要がある。この時点の型署名やC宣言だけでは供給しない。復元を別HTTPS cloneで照合。公開採否、LLVM全件、自然CI、独立審査はCの判断。 [復元記録](https://github.com/wakairo/NewLang_Evidence/tree/e02eba43bbd6bb7cdf92515be5cec0c0a3560199/cycle26/p-owner-sums/receipts)

## 第27回 所有者直和の先行差分

基点 `c7881021ab61c7154c15f9a3f8b850da4ad28a8e`。台帳の4行、通常CHECK／名前付きC17の差、助言18組を固定再現。両入口は ptr 6/18、HeapArray 17/18。範囲内の対は ptr 6/17、HeapArray 17/17。HeapArrayを含む直和の15番whole loanは§26.26aのDeferredで、同番号のptr側は選択済み。固定GCC14.2 Release frontendの基線CLI SHA `ab32d594624df938718b47aa0c70e0b37a13c70dbfb52cb3ecaad369a725879e`。逐次ptr 1/2/3のCHECK中央値 3.520/5.321/7.319ms、同時2/3は精度拒否。同じ公開原本・実行オラクル・個別ログを別HTTPS cloneで復元した。 [基線](https://github.com/wakairo/NewLang_Evidence/tree/8e8ddf2b5c079ba21e333681f13172c8cd0ed2a0/cycle27/p-owner-worlds/baseline)

`dfcf7658` は独立した実確保結果を同時に複数保持し、元の権限を保ったまま whole replace へ渡す。`814708be` はその値の直接 consuming match で各実行結果の元責務を照合。`71cd44c9` は§18.1cの旧06で一回の置換から実旧値を返す。`27ca85af` は旧§18.1c正例の既知空から入れない腕を隔離定義で型・責務まで検査し、実行のcall/退出にその腕の領域を発行しない。計352 native（184、80、48、40）、両ホストCコンパイラと確保失敗。これらは採用前 `b1372cb9198c14b178488bc331e2b0e8782d96db` / tree `38a1392ce8b5e6b86cf514d13cd0174b3ca3fe7d` に統合。GCC/Clang ASan・UBSan holding、CLI追跡3,042/3,042。先行統合の正例は ptr 11/18、HeapArray 17/18。 [固定差分と実行結果](https://github.com/wakairo/NewLang_Evidence/tree/e798dbcc28ecd706dbfa1d8f354f3f8f0c9429cc/cycle27/p-owner-worlds/first-candidates)

`2767b18b` でpaired 07の失敗側スカラーがその実tagに伴う。旧13・助言のCHECK/C17差の次段は、所有者の実元を保持する腕と実際に終了する腕を、元以外の状態も含めて照合中。このメモの時点で先行候補のC調整・独立F、実行時IFの最終固定と18組の残りは進行中。

## 第27回 所有者直和の最終固定

`557e84431a1cc651b0e451183433fa53c7e5d4ed` / tree `cc0c3b4e005eeb038b06fd8568468a34dadd1831` / 直前の14 `c5548368184b5b5af18ddb1c30c4423df1664f16` / その親の09 `76557d369ecb9979601fcad4b4ff25ca4749c999`。同一頭の通常Release frontend SHA-256 `481923162b95158691364a4c31028347f7f149553efac2193b3dc1742043392c`。台帳5行（原本6入力）とM独立7は、通常CHECK・名前付きC17とも成功。固定のptr 18/18、HeapArray 17/18、選択済みpaired 17は双方17/17。追跡3,042/3,042、既存期待の変更0。GCC/Clang O0/O2・通常とASan/UBSanで、paired 856、実行時の返却136、loopと外側loan112、同時／逐次184の観測。Compiler計装でも固定36入力の両入口結果が一致。 [最終固定Evidence](https://github.com/wakairo/NewLang_Evidence/tree/2238576e8b4386b52c3448eada306e732a638471/cycle27/p-owner-worlds/final)

08/16は実早期退出の空tagと正常tailの非所有tagを照合。09は発行済みの条件付きownerをIFの到達辺に結びつける。14は単一の受取ownerと通常Copy引数につき、各退出が実元を返すか終了することを照合。実元は元のAllocation、BackingRegion、root世代、Domainから識別し、終了する辺と保持する辺で残りの状態を確認。実v=0/7、実false/true、元の確保ごとの失敗を検証した。mixed MATCHの片腕だけReturnは両入口 `CUSTODY-MATCH-CONTINUATION`、既存の指定出力は保持。通常2腕と全腕Returnは成功。公開・独立F・Full CIの裁定はC。

同じ入力を基線と候補に交互7回与え、ptr同時1/2/3は3.155/3.939/5.839ms、RSS 3604/4308/5236KiB。逐次は3.012/5.407/6.695ms、3604/4308/5140KiB。全31ファイルのSHAと生成C二件・既存出力・選択測定個票・固定入力の5点を別HTTPS cloneで復元照合。証拠固定後にP所有の重複checkoutの展開と再生成可能なビルド生成物を整理し、約525MiBを回収。元入力、ビルド条件と生ログ、固定履歴、候補と基線の実行ファイル、SDKを保持。 [復元・整理](https://github.com/wakairo/NewLang_Evidence/tree/5a98b6283ec583242d592324d6a2b17bf25bf39e/cycle27/p-owner-worlds/restoration)

## 第27回 混在MATCHの別候補

`3e45dffa958d2db893b1f6a4554e1435d24bbeea` / tree `1f50753562bac78b773376bbb3839d562b670976` / 親 `557e84431a1cc651b0e451183433fa53c7e5d4ed`。GCC14.2 Release frontend SHA-256 `58998578e266eeb4e03b4d4cef586e61623b2dc091eadb64086e142f96d54dce`。Mが規範内と裁定した、片腕がReturnし一方の通常腕だけが続くMATCHを別候補にした。Cの#2646と自然CIは公開済みの固定版で扱う。

通常のMATCH合流を唯一の継続へ適用する。Returnは元の親・腕に結ばれた退出射影を一度使用し、関数境界でtargetと効果を照合。空腕Returnとowner腕Return、外側Copy書込み、外側の実貸出し、通常腕内の別Return、両腕Return、両腕通常を確認した。11形が両入口0、GCC/Clang O0/O2・通常/ASan+UBSan・各OOMの224 native。未閉鎖ownerと早期Returnの書込みによる算術前提不足の目的拒否4件は既存名前付き出力保全。追跡3,042/3,042、助言18組×2と負6の行は親と同じ。別計装4件で `normal=1 changed=1 join_receipt=1 world_sealed=1` と退出個数、通常版の生成Cとのバイト一致を確認。 [差分と検証](https://github.com/wakairo/NewLang_Evidence/tree/37795d19353d517b9afefe961865baf48e9014be/cycle27/p-owner-worlds/mixed-match) [別HTTPS復元](https://github.com/wakairo/NewLang_Evidence/tree/9a5e20953b45e630c9dd0042eabcf3772082f7e4/cycle27/p-owner-worlds/mixed-restoration)

固定基線c788と同じ12条件を交互7回、計168 CHECKで再測定。候補は全条件がCHECK 0。ptr同時1/2/3の中央値は4.005/7.567/8.172ms、RSS 3616/4308/5268KiB、逐次は4.037/7.072/9.442ms、3616/4372/5148KiB。HeapArrayも同じ原本・手順で測定した。時間は共有ホストでの実測。測定一式を別HTTPS cloneで復元し、6ファイルのSHA、168回の個票と入力2件を照合。 [交互測定](https://github.com/wakairo/NewLang_Evidence/tree/f2288b4203ad8b3325c3877261ae0e8036e46ccf/cycle27/p-owner-worlds/mixed-scale)

## 第28回 §18.1c 非到達腕の通常呼出し

Compiler基線 `0a4864c91a5b9d7176f55df9ffaa9de554be9e1d`、tree `d07f6bfa9ef59556487807dc7ac5a3ab8f6f06a4`。公開u1と診断が退行した旧6例は両入口 `P3-INTERNAL`。非到達腕のfragmentが独立した所有木を持たず、腕内の通常calleeのfragmentを登録できなかった。固定P候補 `acff12aa765420b011900b53b6de1640e75525fa`、tree `eaa658821975efa19f43d4e79672cdc06a574d06` は、その腕の中だけで既存の所有木を作って通常の型・呼出しを検査する。実行側のoriginと退出経路を切ったまま、腕の検査後に木ごと破棄する。既存holding登録へu1原文と腕内誤型を追加。 [オーナー指示](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8213466957)

公開7本は両入口で4受理・3目的拒否。拒否は貸出しの逃避 `P8-EXIT-DEPENDENCY`、実の旧値の未消費 `P5-SCOPE-OBLIGATION`、read貸出しへのreplace `P3-TYPE-MISMATCH` で指定先を保全する。実所有者を外に残す対照、実tag、明示Return、実確保失敗を含めGCC14.2/Clang23.1.3 O0/O2、通常とASan+UBSanで128 native。計装frontendで7受理・5拒否の両入口が一致し、受理7本の生成Cも通常版と一致。`p2557_holding.integration` は1/1、既定台帳3,043/3,043で既存3,042行に差なし。GCC Release frontend SHA-256 `7dbaee86be93f2cbd02f871bfe18dc3f2ef8b8ea90bca3546fddc9a751f149a6`。Compilerの公開・LLVM全件・独立検証・採否はCで管理。 [固定証拠](https://github.com/wakairo/NewLang_Evidence/tree/26845585da67a6af0c76ba994b09f7eb7dcdc3f9/cycle28/p-unentered-owner-call)

別HTTPS cloneから固定証拠201ファイル・468,977 bytesをSHA-256照合した。manifest SHA-256 `7e8da85e5d0064c8f0ab8a0d86cbedeb3abf3dbfeecfef31ba92c4d9f3a649e3`。復元u1は両入口0、保存C17とバイト一致、strict GCC14.2 O2のnative終了0と空の確保列を再確認。 [復元対象manifest](https://github.com/wakairo/NewLang_Evidence/blob/26845585da67a6af0c76ba994b09f7eb7dcdc3f9/cycle28/p-unentered-owner-call/SHA256SUMS)
