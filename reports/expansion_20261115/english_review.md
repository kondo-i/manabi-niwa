# 英語新作50問の独立内容確認（2026-11-15）

対象は `english_reading_g1.json` と `english_participles.json`。前ターンの作問原稿を担当を替えて読み、全50問の設問・読解本文・全選択肢・登録正答・解説を確認した。初稿の形だけの検査や作者のチェックを独立内容確認の代わりにはしていない。ブラウザ操作、全既存問の正確性、採択版全範囲対応の合格を意味しない。

## 実際に確認した一次資料と対応

- [文部科学省 外国語編解説](https://www.mext.go.jp/content/20210531-mxt_kyoiku01-100002608_010.pdf)：印刷p50／PDF第53頁「現在分詞や過去分詞の形容詞としての用法」、印刷pp58–60／PDF第61–63頁の読む活動。修飾される名詞と分詞の意味関係、短い実用資料から目的に合う情報を読む学習を参照した。
- [東京書籍R7 NEW HORIZON 1年間計画](https://ten.tokyo-shoseki.co.jp/text/chu/eigo/download/documents/R7eigo_saian_1_2502.pdf?20250130=)：PDF第2頁の自己紹介、第5頁のUnit 7（進行形・メッセージ）と道案内、第6頁Unit 9（過去の肯定・疑問・否定、レポート読解）。本単元は中1年間範囲の短文読解として参照し、1学期時点の既習範囲とは扱わない。
- [東京書籍R7 NEW HORIZON 3年間計画](https://ten.tokyo-shoseki.co.jp/text/chu/eigo/download/documents/R7eigo_saian_3_2502.pdf?20250130=)：PDF第5頁Unit 4のRT1/RT2・文法事項「過去分詞、現在分詞」を確認。名詞に情報を加える場面を参照。

英語の採択出版社と学校の学習進度は未指定。上の計画は参考であり、どの学校でもこの配置という意味ではない。本文は独自の短文で、採択教材本文・指導書設問は転載していない。語注の有無を含む語彙の全件既習判定、採択版の掲載・新出学年の確定は未了。

## 修正した5問と再確認

正答indexはすべて維持した。変更の全フィールドは `english_review_changes.json` に修正前後を保存。

| ID | 判定と修正理由 | 修正後の再判定 |
| --- | --- | --- |
| EX-ENG3P-005 | 改善。`Ken taken by pictures`という極端な誤答を`pictures taken for Ken`へ変更。行為者と受益者の役割の読み違いを問う形にした。解説もfor/byに連動。 | 撮影者Kenの明示によりby Kenだけが適合。 |
| EX-ENG3P-007 | 説明改善。wasを残すと「別の文になる」という初稿の説明を、関係代名詞なしでsongへwas writtenを続けられない形の説明に変更。 | 名詞修飾の分詞句と文の動詞isの区別が説明され、正答文と一致。 |
| EX-ENG3P-016 | 条件・説明の精密化。`books read by Aya`という分詞句のみでは読み終えた時点を必ずしも確定できないため、両行動を既に終えた文脈と明示した。分詞だけで時制を断定しない解説を追加。 | 条件下では「書いた本／読んだ本」に一意。現在の習慣的読書など別文脈を条件で排除。 |
| EX-ENG3P-017 | 和訳精密化。givenは贈答に限定しないため、選択肢と解説の「贈る」を「渡す」へ。 | giverはKen、receiverは書かれていないという根拠は維持。 |
| EX-ENG3P-023 | 改善。EXITという名前の人に作ってもらうという極端な誤答を「EXITと表示されていないドアを使う」へ変更。 | markedによる修飾を読む必要があり、正答は表示のあるドアの利用で一意。 |

上記修正後の5問は、全選択肢・正答・解説まで再読した。他45問は変更していない。修正後に未解消の正答複数・条件不足・登録正答と解説の矛盾は今回の確認範囲では見つからなかった。

## 中1読解25問の全件確認

10種類の独自本文を使い、場所・曜日・持ち物・技能・代名詞・二条件・道案内・時系列・否定・主目的・期限・資料比較を扱う。同じ本文を複数問で使うが、全設問は別であり、本文の重複と設問の重複を区別した。すべて選択式なので自由英作文や口頭での応答を直接評価する教材ではない。

| ID | 独立に求めた正答 | 一意性・内容の確認 |
| --- | --- | --- |
| EX-ENG1R-001 | Room 2 | PlaceのRoom 2が根拠。曜日や時刻を場所と取り違える二択は成立しない。 |
| EX-ENG1R-002 | 火曜日と金曜日 | TuesdayとFridayの両方を照合。木曜/水曜は本文にない。 |
| EX-ENG1R-003 | 鉛筆と紙 | bringの目的語二つがpencilとpaper。ball/lunchは案内にない。 |
| EX-ENG1R-004 | ギターを弾くこと | can guitarとcannot pianoを対照し一意。like musicからピアノ技能は導けない。 |
| EX-ENG1R-005 | 2匹の猫 | themは直前のtwo catsを受け、play withも猫と遊ぶ文脈。 |
| EX-ENG1R-006 | 二つの条件に合う | ギター技能とanimalsを好む二条件を離れた文から結合。 |
| EX-ENG1R-007 | 図書室 | 進む向きを示した案内でlibraryがleftと明記。 |
| EX-ENG1R-008 | 音楽室の隣にある | science roomのnext to music roomが明記され、in/outsideと区別。 |
| EX-ENG1R-009 | 家 | 12:00とat homeを同一行で対応。図書館/駅は別時刻。 |
| EX-ENG1R-010 | テニス→昼食→図書館 | 10時テニス→12時昼食→14時図書館。逆順を排除。 |
| EX-ENG1R-011 | 兄または弟と駅で会う | 16時はbrotherとstation。brotherを兄だけ/弟だけと断定しない選択肢。 |
| EX-ENG1R-012 | 午後3時30分 | 15:30は9〜16時の開館時間内。8:30/16:30は範囲外。 |
| EX-ENG1R-013 | 土曜日は休館日である | SaturdayはClosedに明記。平日の時刻は土曜に拡張しない。 |
| EX-ENG1R-014 | 図書館カード | Please bring your library cardが持参条件。借りる冊数とは区別。 |
| EX-ENG1R-015 | 公園へ行く→サッカーをする→祖母を訪ねる | park/soccerは午前、grandmotherは午後。記述順と時間が一致。 |
| EX-ENG1R-016 | テレビを見ること | did not watch TVの否定を読む。soccer/visitは実行済みと明記。 |
| EX-ENG1R-017 | 公園 | thereは直前the park。後続の祖母の家や未記述の学校は指示対象でない。 |
| EX-ENG1R-018 | C | Cだけがrice・water・not fishの三条件に合う。Aはfish、Bはriceなし。 |
| EX-ENG1R-019 | Aの飲み物はお茶、Bの飲み物は水 | Aはtea、Bはwaterという同種類の情報比較。 |
| EX-ENG1R-020 | 青いペン | 依頼されたredと返答で許可されたblueを区別する。 |
| EX-ENG1R-021 | 今、自分が使っているから | I am using it nowが貸せない理由。持っていない/故障という情報はない。 |
| EX-ENG1R-022 | 土曜日の公園清掃への参加を呼びかけること | Let's cleanが主目的。集合・持物・返信は付随する実用情報。 |
| EX-ENG1R-023 | 返信は金曜日まで、集合は土曜日 | by Fridayは返信期限、Saturdayは集合日。別々の時の役割を区別。 |
| EX-ENG1R-024 | Bag 2 | blueだけではBag 1も合うがcatまで合わせるとBag 2だけ。 |
| EX-ENG1R-025 | かばんに付いた絵の種類 | Bag 1と2は色が共通。絵の種類は差であり区別に使える。 |

## 中3分詞25問の全件確認

| ID | 独立に求めた正答 | 一意性・内容の確認 |
| --- | --- | --- |
| EX-ENG3P-001 | a broken window | brokenが窓の割れた状態。brokeは過去形、breakingは進行する側の形。 |
| EX-ENG3P-002 | made | chairsは製造される対象でmade in Japan。making/makeは指定した受動修飾でない。 |
| EX-ENG3P-003 | サラ | by Saraが書き手。haveは所有であり話し手の執筆を示さない。 |
| EX-ENG3P-004 | book | written by my teacherはbookを修飾。teacherは行為者、deskは所在。 |
| EX-ENG3P-005 | pictures taken by Ken | 写真の撮影者をKenと明記。for Kenは受益者で撮影者とは限らない誤答へ改善。 |
| EX-ENG3P-006 | Aは写真を撮っている少年、Bは少年が撮った写真 | boy takingは能動、pictures takenは受動。二つの中心名詞と行為を区別。 |
| EX-ENG3P-007 | This is a song written by my sister. | song writtenが名詞修飾、This isが文の骨格。関係代名詞なしでwas writtenを残せない説明へ明確化。 |
| EX-ENG3P-008 | looks | made by Yuiはcakeを修飾。文の中心動詞はlooks、byは前置詞。 |
| EX-ENG3P-009 | The chair made by Ken is strong. | made by Kenの前のwasを除き、文の動詞isを一つ残す。第三択にはisがない。 |
| EX-ENG3P-010 | the boy carrying a box | boyが運ぶ側なのでcarrying。box carriedでは中心名詞が箱に変わる。 |
| EX-ENG3P-011 | are | 主語headは複数books。近くの単数grandfatherは一致の基準でない。 |
| EX-ENG3P-012 | books not sold at this shop | books not soldが受動・否定の名詞まとまり。did not sellは定形述語。 |
| EX-ENG3P-013 | この台所で作られた食事は生徒のためのものだ | cookedはmealsを修飾、for studentsは対象。生徒が作ったという情報はない。 |
| EX-ENG3P-014 | spoken | languageは話される対象、spokenが過去分詞。spokeは過去形。 |
| EX-ENG3P-015 | 建設は1920年で、今も使われている | 1920は建設時、is still in useは現在の状態。過去分詞から文全体を過去にしない。 |
| EX-ENG3P-016 | 前はアヤが書いた本、後はアヤが読んだ本 | 書く/読むが完了した条件を追加。書いた本/読んだ本の正答と時の読みを連動し、分詞のみの時制断定を避けた。 |
| EX-ENG3P-017 | ケンがその本を誰に渡したか | by Kenは渡した人、tableは場所。受取人は未記述。giveを贈答にだけ限定する和訳を渡すへ精密化。 |
| EX-ENG3P-018 | students invited to the party | studentsは招待される側でinvited to。現在形inviteやinvitingは指定の受動修飾でない。 |
| EX-ENG3P-019 | a desk made of wood by Ken | of woodは材料、by Kenは作成者。woodを作成者とする前置詞配置は意味不一致。 |
| EX-ENG3P-020 | found | bagが発見される対象。findの過去分詞foundで、findedは形が存在しない。 |
| EX-ENG3P-021 | 科学に興味をもっている子どもたち | interestedは子どもが興味を持つ状態を表す形容詞的用法。中心名詞childrenを保持。 |
| EX-ENG3P-022 | The student chosen as leader is Mika. | studentは選ばれる対象でchosen。choseは過去形、choosingは能動側。 |
| EX-ENG3P-023 | EXITと表示されたドアを使う | useが指示動詞。marked EXITはドアの修飾。非表示ドアという並行な誤答に改善し極端な人物名解釈を除去。 |
| EX-ENG3P-024 | Room A | woodはRoom A、metalはRoom Bに対応。条件は本文内で完結。 |
| EX-ENG3P-025 | メイが写真を撮り、ケンが橋を造った | Meiはphoto撮影、Kenはbridge建設。二つの名詞修飾の行為者を別々に照合。 |

## 件数・データ識別と限界

`english_review_checks.json` で各25 ID・各25正規化問題文、全50問相互の問題文重複0、既存8,848問との正規化文重複0、選択肢内重複0、学年・教科・単元・正答indexを確認した。位置は両単元ともindex 0/1/2が9/8/8。位置や文面数は内容の正確性を証明しない。

| ファイル | 最終SHA-256 |
| --- | --- |
| english_reading_g1.json | `99b7a49a2ff222f7a8b58ba61869c08533f7b3fbca26cb4bfc88559149132f51` |
| english_participles.json | `000a206991636dc6fe20ef78b950cb100faf4c8e6fc498317f00791124b991df` |

修飾語の意味、否定、主語の中心、時の読み、代名詞の参照を各問の条件で確認した。長さ・語尾・正答位置だけで一律に解ける傾向は見つからなかった。ただし実生徒の誤答分析や採択版の語彙負荷測定は未実施。採点・25問開始・結果表示・スマホ導線は親工程で検査する。cua_repl.jsが提供されていない今回の環境ではブラウザQAを起動していない。
