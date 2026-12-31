# 第32回パイロットの準備証跡

基線は設計コミット `55d3547a1fe5bc1909dfd6daefedc3d7b45472f1`。採点の入力、実行のソース、
Dockerfile、較正片、実行と復元手順は親ディレクトリにある。
[設計書](../../ASSURANCE-COMPARISON-DESIGN.md) · [実行・復元手順](../README.md)

- [local](local/) にローカルでの鍵なし試行、CとPankの機械採点対照、初回のDocker構築ログを保存した。
  互換用の既存イメージでは有償ゲートを開かない。初回試行には、Pankが空のextern翻訳単位を出力したときに
  厳格Cのビルドが止まった記録を含む。採点器の修正後、C・Pankの初版・変更後と公開・封印の8枠で通常と
  ASan/UBSanのビルドを確認した。同一構成での再起動でアーカイブの内容が変わらず、収納した3,186ファイルの
  ダイジェストが復元時に一致した。 [修正後の模擬実行](local/compatibility-mock-corrected.tar.gz)
  · [8枠の照合](local/compatibility-mock-corrected.matrix.txt)
- Ubuntu 24.04上の初期CIでは固定Dockerの構築とC・Pankの小片、Lean、CBMC、Evaを確認。
  Why3が同名のZ3の複数構成を拒んだため、版と構成を固定した。WPとWhy3の診断はCIの保存ブランチにある。
  [Z3の確認とWPの版差](https://github.com/wakairo/NewLang_Evidence/tree/e92c8dbd521c858f5ce8fb721dc6e8527bee4fdd/cycle32/v/pilot/preparation/ci-52944255630) · [初回CI](https://github.com/wakairo/NewLang_Evidence/actions/runs/52943213128) ·
  [較正の原ログ](https://github.com/wakairo/NewLang_Evidence/tree/4fecd468d443d74d280bdec9b6e01862486dd965/cycle32/v/pilot/preparation/ci-52943746750)
- Ubuntu 24.04配布のManganeseには、WPのモデルファイルとQedはあるがWPプラグイン本体がなかった。
  公式Frama-C 33.0の固定OCIをC・Pankに共通提供した。公式イメージでEva、WP起動、Why3/Z3の陽性と
  陰性を確認した。外から渡すポインタへの0番・1番の書込みではQedがRTEの1件を閉じられなかったため、
  較正の陽性を自動記憶域の2要素への書込み・読取りと外部frameに固定した。
  [公式イメージの確認・較正の原ログ](https://github.com/wakairo/NewLang_Evidence/tree/cd4ee3cce72659e5fca9e07ef00cbcce9000235c/cycle32/v/pilot/preparation/ci-52945730960)
- [OWNER-SEAL.sha256](OWNER-SEAL.sha256) は有償候補に使う封印の事前指紋。模擬試行には公開可能な別の封印を使用。
  オーナーと主催者が有償用の原本を手元に持ち、実際の初版の著者が全て固定されるまでF5を事前に公開しない。
- 共有Dockerデーモンではストレージ不足が起きた。旧サイクルの再生成可能なコンパイル済みバイナリと
  開発時のDockerビルドキャッシュを整理し、固定イメージの確認は Ubuntu 24.04 のCIへ移した。
  ログにはCloudの代理接続先アドレスを除いたものを保存した。
- 模擬試行の支出欄は合成トークンを使った台帳検証値。APIの呼出しと実支出は0。

添付の再改訂レビューの原文指紋は [REVIEW.sha256](REVIEW.sha256) に保存した。
