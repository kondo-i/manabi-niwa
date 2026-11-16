# 修正後の候補再文脈確認

ChatGPT制作者内の修正後候補の再文脈確認（Claude監査ではない）。現行本文を新規実読し、前回判定を現行への合格根拠として継承していない。

正本: `/workspace/manabi-niwa/data/cycle1-20261116/final/questions.json`
SHA256: `736b5210a25421a914174673175936b3d5c9de25c013744e305cce523cb4a08b`
機械出力: `/tmp/manabi-cycle1-verify-pme3t1mo`

漏れ22候補（英語19・数値3）、非numeric近似13ペア、旧文6件と修正ペアQ04/Q05を再読。参照先を含む50ユニークIDの現在本文を実読した。今回の対象候補について前回判定の継承・未読による補完は行っていない。

## Q04/Q05の指摘を再読した結果

現行Q04はhave to cleanを部屋の掃除義務と読む一文の内容理解。現行Q05は提出義務と印刷不要を二つの動作へ正しく対応させ、不要を禁止と混同しないことを問う。have toだけを補う日本語→英語の単純逆引きは現行Q05にはなく、前回指摘した特定の逆向き構造は変更されている。

義務を表すhave toなど同一単元の一般規則は共有する。この個別修正の確認を、全体の意味重複件数や内容合格の結論へ拡張しない。

現行Q05の正答は「金曜日までの提出は必要だが、印刷する必要はない」。誤答は二動作への義務/不要の逆対応と、不要/禁止の取り違えを扱う。

## 機械出力の扱い

機械PASSは構造・算術・記録充足の範囲。本記録でも内容合格の根拠としていない。 31→22の減少にはQ05の正答がhave to単独でなくなり文字列照合の対象が変わった効果がある。消えた9候補を9個の実漏れ修正とは扱わない。

## 漏れ22候補の個別分類

|候補|解説ID → 他問ID|一致|現在本文からの理由|
|---|---|---|---|
|LEAK-R01|C1-ENG-G1-F03-Q01 → C1-ENG-G3-F02-Q02|made|shared_inflection_spelling_distinct_grammar：現解説のmadeはyesterdayに合うmakeの過去形。相手はa bicycleを受け身の意味で後置修飾する過去分詞の補充。同じ綴りの活用知識を使うが、過去の述語と名詞修飾では判断対象が異なる。|
|LEAK-R02|C1-ENG-G1-F03-Q02 → C1-ENG-G1-F03-Q04|did|shared_general_grammar_rule：現解説はDidの後に原形seeを置く規則を説明する。相手はDid you goへのYes, I didという短い応答。疑問文を作る助動詞と短い返答を対応させる課題は別であり、Didという共通語の一致。|
|LEAK-R03|C1-ENG-G1-F03-Q03 → C1-ENG-G1-F03-Q04|did|shared_general_grammar_rule：現解説はdid notの後に原形watchを置く規則。相手は肯定の短い応答didを補うため、同じ助動詞が使われても否定文内の動詞形と応答形式の違いがある。|
|LEAK-R04|C1-ENG-G1-F04-Q03 → C1-ENG-G1-F03-Q03|watch|shared_word_in_rejected_form：現在進行形の否定でam notの後に原形watchを置けないという誤答説明。相手ではdid notの後に原形watchを置く。watchの可否を決める前後の構文条件が異なる。|
|LEAK-R05|C1-ENG-G2-F01-Q03 → C1-ENG-G2-F01-Q01|mustnot|shared_general_grammar_rule：must wearが義務であってmust notの禁止ではないと説明する対比語句。相手の博物館でのrun禁止に固有の条件を引用しているのではなく、mustの肯否の意味対比を共有する。|
|LEAK-R06|C1-ENG-G2-F02-Q01 → C1-ENG-G1-F03-Q04|did|phrase_component_distinct_function：didはdid not have toという過去の不要表現の成分。相手のYes, I didは肯定の短答で、走る必要の有無の読解と同じ答え関係ではない。|
|LEAK-R07|C1-ENG-G2-F02-Q02 → C1-ENG-G1-F03-Q04|did|shared_general_grammar_rule：did not have toとbut she didの二節を読み、不要だが実際には調理したと説明する。相手は過去疑問への短い肯定応答で、didの代用機能など一般規則が転移する関係。|
|LEAK-R08|C1-ENG-G2-F02-Q03 → C1-ENG-G1-F03-Q04|did|phrase_component_distinct_function：did not have to内のdidが一致するが、解説は着用不要と実際の着用は不明という情報の区別。相手はDid you goへの応答形式の補充で、課題が異なる。|
|LEAK-R09|C1-ENG-G2-F02-Q04 → C1-ENG-G1-F03-Q04|did|phrase_component_distinct_function：現解説のdidはdid not have to helpの一部で、不要から行動を断定しない読解。相手の短い肯定応答とは文中での役割・要求する判断が異なる。|
|LEAK-R10|C1-ENG-G2-F02-Q05 → C1-ENG-G1-F03-Q04|did|shared_general_grammar_rule：現解説はdid not have to bringとdid not bringを区別する過去の否定文法。相手に共通するのは過去の助動詞didで、持参の不要と公園へ行った肯定応答は別内容。|
|LEAK-R11|C1-ENG-G2-F03-Q01 → C1-ENG-G3-F01-Q01|for|shared_preposition_distinct_construction：目的表現としてfor borrowのforに原形を直接続けられないと説明する。相手は継続期間three yearsを導くfor。目的を表す誤用対比と期間前置詞の区別が必要。|
|LEAK-R12|C1-ENG-G2-F03-Q03 → C1-ENG-G3-F01-Q01|for|shared_preposition_distinct_construction：for catchを目的句にできないという誤答説明。相手は現在完了の継続期間for three yearsであり、forの後続要素と機能が異なる。|
|LEAK-R13|C1-ENG-G2-F03-Q05 → C1-ENG-G3-F01-Q01|for|shared_preposition_distinct_construction：現解説は目的のfor makeという組合せを退ける。相手は期間名詞句three yearsの前のforを選ぶため、同じ単語でも正誤条件は共有していない。|
|LEAK-R14|C1-ENG-G3-F02-Q02 → C1-ENG-G1-F03-Q01|made|shared_inflection_spelling_distinct_grammar：現解説は自転車を説明する過去分詞made。相手はyesterdayの出来事を述べる過去形madeで、綴りは同じでも受け身の修飾関係と時制活用を問う箇所は異なる。|
|LEAK-R15|C1-ENG-G3-F02-Q03 → C1-ENG-G3-F02-Q01|written|shared_participle_distinct_task：現解説はwritten by Yumiがstoryを説明すると読んで書かれた物を選ぶ。相手はletterを修飾する過去分詞writtenの形の補充。一般的な過去分詞句は共有するが、修飾先読解と語形選択の課題を区別した。|
|LEAK-R16|C1-ENG-G3-F03-Q02 → C1-ENG-G3-F03-Q05|that|shared_relative_pronoun_distinct_function：現解説のthatはa cameraを受ける関係節主語で、takesとの数一致を説明する。相手のthatはpaintedの目的語に当たり省略を問うので、主格と目的格の機能が違う。|
|LEAK-R17|C1-ENG-G3-F03-Q03 → C1-ENG-G3-F03-Q05|that|shared_relative_pronoun_distinct_task：that Emi wroteの主語Emiを読んで書き手を選ぶ説明。相手はthat I paintedから省略できるthatを選ぶ。目的格関係節の構造は共有するが、省略の条件を直接説明している一致ではない。|
|LEAK-R18|C1-ENG-G3-F03-Q04 → C1-ENG-G3-F03-Q01|who|shared_relative_pronoun_rule_distinct_task：現解説はwhoがThe boyを受けhelpedの主語であると説明する。相手は人のa friendに主格関係代名詞whoを補う。人の主格関係代名詞の一般規則は共有するが、助けた側の読解と語の補充を分けた。|
|LEAK-R19|C1-ENG-G3-F04-Q05 → C1-ENG-G1-F03-Q04|did|shared_general_grammar_rule：現解説はwhere did they goの直接疑問語順とdid wentの組合せを退ける。相手は過去疑問へのYes, I didという応答で、助動詞の一般知識の共有。|
|LEAK-R20|C1-SOC-G1-F01-Q01 → C1-MAT-G2-F01-Q01, C1-MAT-G2-F02-Q01, C1-MAT-G3-F01-Q01, C1-MAT-G3-F02-Q01, C1-SCI-G1-F01-Q01, C1-SCI-G1-F04-Q05|2|numeric_coincidence_different_quantity_and_units：2は北緯の地点の個数（アとイ）。相手6問の2はx、変化の割合、根号外の係数、二次方程式の大きい解、密度2 g/cm³、伸び2 cm。対象と単位を取り払った数の一致である。|
|LEAK-R21|C1-SOC-G1-F02-Q02 → C1-MAT-G2-F01-Q01, C1-MAT-G2-F02-Q01, C1-MAT-G3-F01-Q01, C1-MAT-G3-F02-Q01, C1-SCI-G1-F01-Q01, C1-SCI-G1-F04-Q05|2|numeric_coincidence_different_quantity_and_units：2は比較対象の月の個数（7月と1月）。相手6問では数学的な値または密度・長さであり、月の個数との数量関係はない。|
|LEAK-R22|C1-SOC-G3-F04-Q02 → C1-MAT-G2-F01-Q01, C1-MAT-G2-F02-Q01, C1-MAT-G3-F01-Q01, C1-MAT-G3-F02-Q01, C1-SCI-G1-F01-Q01, C1-SCI-G1-F04-Q05|2|numeric_coincidence_different_quantity_and_units：2は定期購入の「2回目以降」という順序を示す。相手6問は数学の値や密度・伸びなので、序数と解答値の一致をそのまま答え内容の共有とは扱わない。|

## 非numeric近似13ペアの再読

|候補|ペア|現在本文からの理由|
|---|---|---|
|ND-N01|C1-JPN-G1-F01-Q01 / C1-JPN-G1-F01-Q02|現行Q01は「観察する」から注意して詳しく見る行為を選び、Q02は「推測する」から既知を基に未知を考える行為を選ぶ。直接見ることと思考による導出という異なる語義を問う。解説でも両者の違いが示され、同義を逆向きに問う形式ではない。|
|ND-N02|C1-JPN-G1-F01-Q01 / C1-JPN-G1-F01-Q03|現行Q01の正答は対象を詳しく見る行為、Q03の正答は話や文章の大事な点を短くまとめる行為。共通なのは「意味として適切なもの」という設問型であり、対象語と答える意味操作は異なる。|
|ND-N03|C1-JPN-G1-F01-Q01 / C1-JPN-G1-F01-Q04|現行Q01は詳しく見る行為、Q04は共通特徴を基準に群に分ける行為を正答とする。観察と分類は調べ方として関連しても、見ることと群分けの語義は同一ではない。|
|ND-N04|C1-JPN-G1-F01-Q01 / C1-JPN-G1-F01-Q05|現行Q01は注意して詳しく見る行為、Q05は複数の物事を照合して共通点・相違点を調べる行為を問う。観察結果を比較に使えても同義の反転問題ではない。|
|ND-N05|C1-JPN-G1-F01-Q02 / C1-JPN-G1-F01-Q03|現行Q02は分かっている事柄から未知を考える行為、Q03は話や文章の大事な点を短くまとめる行為を問う。推論と要点短縮という独立した語義判断である。|
|ND-N06|C1-JPN-G1-F01-Q02 / C1-JPN-G1-F01-Q04|現行Q02は未知の事柄の導出、Q04は共通する特徴による群分け。分類時に考えることはあっても、両問の正答が定義する行為は異なる。|
|ND-N07|C1-JPN-G1-F01-Q02 / C1-JPN-G1-F01-Q05|現行Q02の正答は既知を基に未知を考えること、Q05は照合して共通点や相違点を調べること。比較を手掛かりに推測する状況はあり得るが、その関連は同義ではない。|
|ND-N08|C1-JPN-G1-F01-Q03 / C1-JPN-G1-F01-Q04|現行Q03は話や文章の要点を短くまとめること、Q04は特徴に基づく群分けを問う。情報を整理する点は共通しても、要約と分類の定義は異なる。|
|ND-N09|C1-JPN-G1-F01-Q03 / C1-JPN-G1-F01-Q05|現行Q03の正答は要点を保つ短縮、Q05の正答は複数対象の照合。どちらの選択肢・解説も、それぞれの対象語から別の行為を選ぶ構成である。|
|ND-N10|C1-JPN-G1-F01-Q04 / C1-JPN-G1-F01-Q05|現行Q04は共通特徴による群分け、Q05は共通点・相違点の調査。比較が分類の準備になっても、分類結果と比較の操作を同じ意味で逆に問う組ではない。|
|ND-N11|C1-JPN-G3-F01-Q01 / C1-JPN-G3-F01-Q03|現行Q01「相対的」は他との関係・比較によって定まる性質、Q03「普遍的」は対象範囲全体に共通して成り立つ性質を問う。比較への依存と範囲全体への適用は別の概念である。|
|ND-N12|C1-JPN-G3-F01-Q01 / C1-JPN-G3-F01-Q04|現行Q01「相対的」は関係や比較により定まる性質、Q04「暫定的」は正式決定まで仮に定める性質を問う。解説も比較の基準と決定の確定度をそれぞれ示しており、同義の反転ではない。|
|ND-N13|C1-JPN-G3-F01-Q03 / C1-JPN-G3-F01-Q04|現行Q03「普遍的」は範囲全体に共通して成り立つ性質、Q04「暫定的」は正式決定までの仮決定を問う。適用範囲の共通性と決定の暫時性は異なる判断対象である。|

## 旧文6候補の再読

|候補|ID・機械の欄名|現在本文からの理由|
|---|---|---|
|OLD-01|C1-JPN-G2-F04-Q05 / correct_answer|現行の設問は「むしろ」の文脈上の働きを問い、正答は近道という捉え方を退け遠回りと捉える方が適切と示すこと。旧「どちらかといえば」は設問・選択肢・正答・解説に見られず、self_audit.eで旧稿の弱さを確認し近似語置換をやめた履歴としてのみ記述されている。候補field=correct_answerは元変更記録欄名であり、現行実所在self_audit.eと区別する。|
|OLD-02|C1-MAT-G1-F04-Q01 / self_audit.f|一致文自体は現解説の第2文が三角形の半分の欠落、第3文が底面間距離を掛けない誤りを説明することのself_audit.f要約であり、誤った旧定義とは扱わない。その後続文は、初稿の「二つの三角柱で直方体」という確認方法を撤回し、同じ底辺・高さの長方形との面積比較に直した履歴。現行生徒用解説の最終文もこの面積比較になっている。|
|OLD-03|C1-MAT-G1-F04-Q02 / self_audit.f|一致文自体は現解説の第2文が三角形の半分の欠落、第3文が底面間距離を掛けない誤りを説明することのself_audit.f要約であり、誤った旧定義とは扱わない。その後続文は、初稿の「二つの三角柱で直方体」という確認方法を撤回し、同じ底辺・高さの長方形との面積比較に直した履歴。現行生徒用解説の最終文もこの面積比較になっている。|
|OLD-04|C1-MAT-G1-F04-Q03 / self_audit.f|一致文自体は現解説の第2文が三角形の半分の欠落、第3文が底面間距離を掛けない誤りを説明することのself_audit.f要約であり、誤った旧定義とは扱わない。その後続文は、初稿の「二つの三角柱で直方体」という確認方法を撤回し、同じ底辺・高さの長方形との面積比較に直した履歴。現行生徒用解説の最終文もこの面積比較になっている。|
|OLD-05|C1-MAT-G1-F04-Q04 / self_audit.f|一致文自体は現解説の第2文が三角形の半分の欠落、第3文が底面間距離を掛けない誤りを説明することのself_audit.f要約であり、誤った旧定義とは扱わない。その後続文は、初稿の「二つの三角柱で直方体」という確認方法を撤回し、同じ底辺・高さの長方形との面積比較に直した履歴。現行生徒用解説の最終文もこの面積比較になっている。|
|OLD-06|C1-MAT-G1-F04-Q05 / self_audit.f|一致文自体は現解説の第2文が三角形の半分の欠落、第3文が底面間距離を掛けない誤りを説明することのself_audit.f要約であり、誤った旧定義とは扱わない。その後続文は、初稿の「二つの三角柱で直方体」という確認方法を撤回し、同じ底辺・高さの長方形との面積比較に直した履歴。現行生徒用解説の最終文もこの面積比較になっている。|

旧文候補のfieldは元の変更記録の欄名で、現在の文字列所在を保証する欄ではない。国語の実所在はself_audit.e、数学5件の一致文はself_audit.fの現解説要約であり、その後の撤回履歴と区別した。

## 実読・継承・未確認の範囲

以下50IDのprompt・全choices・correct_answer・全explanationを現行SHAから新規実読した。近似・旧文14IDのself_audit.e/fも再読。対象候補に未読・前回判定継承はない。

- `C1-ENG-G1-F03-Q01`
- `C1-ENG-G1-F03-Q02`
- `C1-ENG-G1-F03-Q03`
- `C1-ENG-G1-F03-Q04`
- `C1-ENG-G1-F04-Q03`
- `C1-ENG-G2-F01-Q01`
- `C1-ENG-G2-F01-Q03`
- `C1-ENG-G2-F01-Q04`
- `C1-ENG-G2-F01-Q05`
- `C1-ENG-G2-F02-Q01`
- `C1-ENG-G2-F02-Q02`
- `C1-ENG-G2-F02-Q03`
- `C1-ENG-G2-F02-Q04`
- `C1-ENG-G2-F02-Q05`
- `C1-ENG-G2-F03-Q01`
- `C1-ENG-G2-F03-Q03`
- `C1-ENG-G2-F03-Q05`
- `C1-ENG-G3-F01-Q01`
- `C1-ENG-G3-F02-Q01`
- `C1-ENG-G3-F02-Q02`
- `C1-ENG-G3-F02-Q03`
- `C1-ENG-G3-F03-Q01`
- `C1-ENG-G3-F03-Q02`
- `C1-ENG-G3-F03-Q03`
- `C1-ENG-G3-F03-Q04`
- `C1-ENG-G3-F03-Q05`
- `C1-ENG-G3-F04-Q05`
- `C1-JPN-G1-F01-Q01`
- `C1-JPN-G1-F01-Q02`
- `C1-JPN-G1-F01-Q03`
- `C1-JPN-G1-F01-Q04`
- `C1-JPN-G1-F01-Q05`
- `C1-JPN-G2-F04-Q05`
- `C1-JPN-G3-F01-Q01`
- `C1-JPN-G3-F01-Q03`
- `C1-JPN-G3-F01-Q04`
- `C1-MAT-G1-F04-Q01`
- `C1-MAT-G1-F04-Q02`
- `C1-MAT-G1-F04-Q03`
- `C1-MAT-G1-F04-Q04`
- `C1-MAT-G1-F04-Q05`
- `C1-MAT-G2-F01-Q01`
- `C1-MAT-G2-F02-Q01`
- `C1-MAT-G3-F01-Q01`
- `C1-MAT-G3-F02-Q01`
- `C1-SCI-G1-F01-Q01`
- `C1-SCI-G1-F04-Q05`
- `C1-SOC-G1-F01-Q01`
- `C1-SOC-G1-F02-Q02`
- `C1-SOC-G3-F04-Q02`

今回の指定候補範囲で追加の未解決具体指摘は記録していない。上記Q04/Q05の特定構造の変更確認を全体の内容合格に拡張しない。

## 残る確認範囲

- 実読は候補の参照先と修正ペアを含む50ID。残る250問の本文意味監査や候補外全組合せの意味重複探索は今回実施していない。
- 153件のdeclared_numeric_drill近似ペアは、今回の13件個別意味分類の対象外。
- 一般規則の説明が後の関連問題を解く学習効果を持つ点は残る。共有規則と他問の固有情報・固有解答引用の違いを分類したもので、全体の漏れの有無を確定していない。
- 旧文は設問JSONの生徒用4欄とself_audit欄の用途を読んで区別した。表示・書き出し実装は再検証していない。
- この再確認はClaude監査、全問合格、全体の意味重複件数、漏れの完全な有無の判定ではない。

この再確認で新規作成する成果物はfinal_heuristic_context_recheck.jsonと.mdのみ。原稿・正本・コードは変更していない。
