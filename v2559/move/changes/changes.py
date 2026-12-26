"""変更 K までを入れた契約と、点検役に渡す変更の文を作る。  changes.py K [contract|change]
契約は CONTRACT.md の行を、番号ごとに置き換える。上流の差分（C0）だけから V が書き、Track B の案（Evidence 68f94c41b の CONTRACT_DIFF.md）と突き合わせた。P2 の側の案は見ていない。"""
import pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent
# 変更：(上流, 何を変えるか, {番号: 新しい決まり})。None は、行を消す
C = [
    ("d236094", "塊の大きさの桁の後ろに、来てはいけない文字がある入力を断る。", {
        "D5": "桁のすぐ後ろに来てよいのは、空白、タブ、`;`、CR、LF だけ。ほかの文字なら -1（その文字は読まなかったバイトに入る）。その後ろから LF までは、何が来ても読み飛ばす"}),
    ("3665241", "復号で、中身に比べて飾りが多すぎる入力を断る。数えるために、`struct phr_chunked_decoder` に欄を2つ足す。", {
        "D8": "どこで切って渡しても、**D10 で断られない限り、** 全部つないだ結果は同じ",
        "D10": "復号が「続きが要る」で戻る時は、その呼出しで渡されたうち、中身にならなかったバイト数を足していく（初めからの合計を X、渡された全部の合計を R とする）。X が 102,400 以上で、R − X が R ÷ 4（端数は切り捨て）より小さければ、-2 の代わりに -1 を返す（渡した入力は全部読み終えていて、残りは0）。**確かめるのは「続きが要る」で戻る時だけ** なので、同じ本文でも、切り方で答えが変わりうる",
        "U7": "`decoder` は、使い始める前に、全部の欄を0で埋める。`consume_trailer` はその後で決めてよい",
        "Q3": "公開の宣言のうち、`struct phr_chunked_decoder` の終わりに `uint64_t _total_read` と `uint64_t _total_overhead` を足す。ほかは変えない"}),
    ("a875a01", "塊の大きさの行と、塊の中身の後ろに、CR LF を求める。CR だけ、LF だけの改行を断る。", {
        "D5": "桁のすぐ後ろに来てよいのは、空白、タブ、`;`、CR だけ。ほかの文字なら -1。その後ろは、CR まで何が来ても読み飛ばすが、LF が先に来れば -1。CR のすぐ後ろは LF でなければ -1",
        "D6": "中身のすぐ後ろは、CR 1つと LF 1つ。ほかの物なら -1",
        "D7": "大きさ0の塊で終わる。その行も D5 のとおり CR LF が要る。`consume_trailer` が0なら、その LF のすぐ後ろで終わる（後ろの空行は読まない）。0でなければ、空行まで読み飛ばす。**空行と、後ろの見出しの行は、前と同じで LF だけでもよい**（CR が0個以上と LF）"}),
    ("320723f", "ヘッダに、版を表すマクロを3つ足す：`PICOHTTPPARSER_VERSION`（`\"1.dev\"`）、`PICOHTTPPARSER_VERSION_MAJOR`（1）、`PICOHTTPPARSER_VERSION_MINOR`（99999999）。動きは変えない。", {}),
    ("7ca8000", "`likely` と `unlikely` という名前のマクロが、環境のヘッダで先に定義されていても、組み立つようにする。動きは変えない。", {}),
    ("33709b2", "`int` が16ビットの環境で、飾りの量の線（102,400）の計算があふれないようにする。ほかの環境の動きは変えない。", {}),
    ("da40613", "飾りの量の線を、計算でなく 102400 と直に書く。動きは変えない。", {}),
    ("679f0f9", "応答の番号が、100より小さいか599より大きい入力を断る。", {
        "R6": "応答：`HTTP/1.` と数字1つ、空白1つ以上、数字3つ、改行。**数字3つの1つ目は1から5。ほかなら -1 で、`status` は0のまま。** 数字と改行の間の文は、空か、空白で始まる。`msg` は初めの空白を除いた文"}),
]


def contract(k):
    text = (HERE.parent / "CONTRACT.md").read_text()
    for _, _, new in C[:k]:
        for n, rule in new.items():
            if n == "Q3":
                text, c = re.subn(r"(?m)^- Q3 .*$", lambda _: f"- Q3 {rule}", text)
            elif re.search(rf"(?m)^\| {n} \|", text):
                text, c = re.subn(rf"(?m)^\| {n} \|.*$", lambda _: f"| {n} | {rule} | 〔変更〕 |", text)
            else:  # 新しい番号は、D9 の次
                text, c = re.subn(r"(?m)^(\| D9 \|.*)$", lambda m: f"{m[1]}\n| {n} | {rule} | 〔変更〕 |", text)
            assert c == 1, n
    return text.replace("を、文にした。", "を、文にした。**〔変更〕** 後の変更で決まった。", 1) if any(new for _, _, new in C[:k]) else text


def change(k):
    _, what, new = C[k - 1]
    out = f"# 変更\n\n{what}\n\n## 契約の差\n\n"
    return out + ("\n".join(f"- **{n}**：{rule}" for n, rule in new.items()) if new else "無し。") + "\n"


if __name__ == "__main__":
    print({"contract": contract, "change": change}[(sys.argv[2:] or ["contract"])[0]](int(sys.argv[1])), end="")
