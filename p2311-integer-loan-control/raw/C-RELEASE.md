Track **P — sole production compiler actor**。C RELEASE。実際の開始はPのACTUALで記録する。

## 目的と固定基点

保護main **6de0b3990f18d2e09b18b88e9333f69d96ee4186**、tree **e21c291f6c88ea4b63d8c1e91036c4c2e47c50eb**。Pank Minus 0.8 の選択済み規則（§§8.4、13.8、17.4、18.2、19.1、27.8）で、独立作者が書いた原本を目的の観測まで通す。[#2136の提言](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7802088514)。前回は整数write loanの入口を開いた。今回はread・write・store・replaceの逐次合成と、原本01/02の観測関数を止める非終端分岐を、検証できる一つのPRとして扱う。

## 編集前に固定する合格条件

- [R #2308 のFIRST](https://github.com/wakairo/NewLang_Compiler/issues/2308#issuecomment-7799080496) の原本5件。正例r01/r02/r03を、通常CHECKと真正なownedからstrict C17/nativeまで通す。元 oracle の read結果7、store後9、replace旧値4と後の値9を元assertで確かめる。同じ根拠を別の選択済みordinary整数型（例 u8）と逆方向の逐次read→writeでも確かめる。終了したloanが後続loanを不必要に止めない。負例r04はread binderへのstoreをmodeで、r05はending scopeへの依存の逃避で静的拒否する。先行unsupported拒否には点を与えない。原本・oracleは[固定Evidence](https://github.com/wakairo/NewLang_Evidence/tree/bdc963a66b35352ebd8ef3677f69a3fa14063104/r2308-20261217)。
- [R #2303 のFIRST](https://github.com/wakairo/NewLang_Compiler/issues/2303#issuecomment-7796279472) の原本4件。01（順序付きreplaceと除算、商7／cell 0）と02（加減算、0／236）は元バイトで通常CHECK、真正owned、strict C17 O0/O2、時間上限付きnativeの正常終了を既定checkと真の明示assumeで観測する。両原本の非終端elseは、branchの真正な制御辺に基づいて扱い、正常結果やjoinを捏造しない。元観測関数を変更せず、誤った値で正常終了しないことを別の安全な有界対照と生成Cの確認で区別する。03は実ゼロ除数を静的拒否し、04は既定checkで診断付きtrap。偽のassumeを実行しない。
- 既存の固定field・read/store・pointer・swapの採用済み経路、現在性・アクセス・失効・実評価順・一回評価、OOM/rollback／失敗時の無出力と既存出力保全を維持する。必要な正負・兄弟形は既存の機構の一般性で説明する。互換変更の範囲は実物と照合する。上記で固定した9原本は過去のFIRST・REDを保全し、最初の停止層と最終到達を別欄で記録する。

## 実装の裁量とSTOP

Pが実装の機長。局所的なC17合成、共通のentry／operation判定、既存経路を置き換える範囲、内部増分、検査と安全な修復の順序はPが選ぶ。今回の合格条件を前提に、関数全体のprofile選択のために既に証拠があるoperationが排除される箇所を調べる。共通処理で置換した未使用経路は同じ変更で退役させる。direct C17と既存の証拠契約の範囲内で整理を認可する。全面的な発行器の移行、ABIや言語規則、公開issuerまたは信頼境界を変える必要が出たらそのscopeをSTOP C。設計理由、初回からの意図的な対応と非対応、旧経路を残す観測根拠を共有する。B/Cの構造評価を待たず着手してよい。

Pは自身の環境で実基点と親・treeをGETし、ACTUAL・編集前FIRSTをown IssueへPOST／個別GET。元9原本のhash・oracleと無変更基点を照合し、今回触れるloan/分岐の入口と契約を先に整理する。正常・負例・sanitizer・既存CLI/OOM（共通入口を触る場合は全sanitizerを公開前に一度。現実的な環境障害があれば根拠と未実行範囲を報告）を含め、既存のPメモと過去の手戻りを踏まえてまとまった初回公開を目指す。安全な同scopeの自律修復と**Draft PR 1件の公開・同PR更新まで認可**。安全性問題、合格条件不達、証拠喪失、新たな設計裁定の必要は影響範囲をSTOPしCへ。公開時はown IssueにHEAD/base/tree・最初の停止層と到達件数・証拠をPOST／個別GET。Cが独立審査、Required CI、採否を担当する。

**証拠公開の継続承認。** 公開用のPank source、oracle、raw log、build logは、秘密・資格情報・非公開の第三者資料を除き、公開 NewLang_Evidence の証拠用refに保存してよい。通常の公開対象ごとの再承認は不要。新しい実測は専用作業ディレクトリを基点に相対pathで実行・記録し、元rawは不変。絶対pathを含む旧rawは元の来歴を保持し、新規保存時は公開scope外の情報を含まないことを確認する。自動審査が拒否した操作はその理由を記録してCへ。
