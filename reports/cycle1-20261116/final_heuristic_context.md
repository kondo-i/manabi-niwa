# 最終候補の文脈確認

ChatGPT制作者内の最終候補文脈確認（Claude監査ではない）。指定の最終正本と機械出力を新規実読し、前段の判定を継承せずに分類した。

正本: `/workspace/manabi-niwa/data/cycle1-20261116/final/questions.json`
SHA256: `0ea0e20dad606620a3553c32a4e5ccad35ab95af501231af376bdaea6c616255`

本報告はこのSHAの実読と指摘として固定する。制作ルートによるQ05修正後の正本には判定を継承せず、新しい正本・候補出力で再確認が必要。

漏れ候補31件、非numeric近似13ペア、旧文候補6件を個別分類。参照先を含む実読ユニークIDは51件。JSONに各ID・根拠本文・分類を記録した。機械の166近似ペア中153件はdeclared_numeric_drillで、本確認の13ペアに含めていない。

## 具体的に残る論点

R-01: `C1-ENG-G2-F01-Q04` はhave toの英文から義務の意味を選び、`Q05` は義務の日本語からhave toを選ぶ。同じ形式と意味の対応を逆向きに問うため、独立した概念問題として数える場合は意味重複リスクが残る（LEAK-08）。行為文脈は掃除と提出で異なるが、この差だけで論点は解消しない。原稿変更は行っていない。

## 漏れ候補31件の文脈分類

英語の28件は同じ活用語・助動詞・前置詞・関係代名詞または一般規則の共有を含む。そのうちLEAK-08は上記の逆向き意味対応として別に扱った。社会の3件は個数・月数・序数の2が、無単位の数学値や密度・長さの2に一致したもの。共通知識の学習効果と、他問の固有情報の引用を区別した。

|候補|解説ID → 他問ID|一致|分類と理由|
|---|---|---|---|
|LEAK-01|C1-ENG-G1-F03-Q01 → C1-ENG-G3-F02-Q02|made|shared_inflection_spelling_distinct_grammar：makeの過去形madeを説明している。対象問はa bicycleを修飾する過去分詞madeで、同じ綴りでも過去の述語と受け身の後置修飾という別の文法判断。自転車・製造地という対象問固有の情報は引用していない。|
|LEAK-02|C1-ENG-G1-F03-Q02 → C1-ENG-G1-F03-Q04|did|shared_general_grammar_rule：Didの後に原形seeを置く規則の説明。対象問はDid you goへの肯定の短い応答didを問うため、疑問文内の助動詞という共通語だけでは短い応答の選択は示されない。|
|LEAK-03|C1-ENG-G1-F03-Q03 → C1-ENG-G1-F03-Q04|did|shared_general_grammar_rule：did notと原形watchの組を説明している。対象問のYes, I didという短い肯定応答とは構文上の役割が異なる。|
|LEAK-04|C1-ENG-G1-F04-Q03 → C1-ENG-G1-F03-Q03|watch|shared_word_in_rejected_form：現在進行形の否定では原形watchをam notの後に置けないと退ける説明。対象問では過去否定did notの後にwatchを置くため、同一動詞でも要求される構文条件が異なる。|
|LEAK-05|C1-ENG-G2-F01-Q01 → C1-ENG-G2-F01-Q05|haveto|shared_general_grammar_rule：禁止must notとの対比としてhave toは必要を表すと説明する。対象問は提出義務の補充で、英語表現の一般的な意味対比が共有される。|
|LEAK-06|C1-ENG-G2-F01-Q02 → C1-ENG-G2-F01-Q05|haveto|negated_phrase_substring_general_rule：do not have toの意味を述べ、否定の対象としてhave toに言及する。対象問の肯定义務have toと、否定全体do not have toを同一の答え内容として扱わない。|
|LEAK-07|C1-ENG-G2-F01-Q03 → C1-ENG-G2-F01-Q01|mustnot|shared_general_grammar_rule：must wearの肯定义務とmust notの禁止を区別するための語句。対象問の博物館での禁止を引用しているのではなく、mustの肯定と否定の一般的な意味対比。|
|LEAK-08|C1-ENG-G2-F01-Q04 → C1-ENG-G2-F01-Q05|haveto|same_form_meaning_reversal_overlap_risk：Q04はhave to cleanを「掃除しなければならない」と読む英語→意味、Q05は「提出する必要がある」からhave toを補う意味→英語。同じhave toと義務の対応を逆向きに問い、行為の文脈が異なっても核心の意味判断が重なる。固有の用紙・曜日を漏らす一致ではないが、独立した概念問題としての意味重複リスクは残る。|
|LEAK-09|C1-ENG-G2-F01-Q05 → C1-ENG-G2-F01-Q01|mustnot|shared_general_grammar_rule：have toの義務に対する誤答must notを禁止として退ける。対象問は博物館の禁止で、一般的な禁止表現の共有として読む。|
|LEAK-10|C1-ENG-G2-F02-Q01 → C1-ENG-G1-F03-Q04|did|phrase_component_distinct_function：did not have toという過去の不要表現の一部didが一致する。対象問はYes, I didという肯定応答であり、不要の意味からその短答は直接示されない。|
|LEAK-11|C1-ENG-G2-F02-Q01 → C1-ENG-G2-F01-Q05|haveto|negated_phrase_substring_general_rule：一致するhave toはdid not have to全体の一部で、解説の主張は必要がなかったこと。対象問の肯定义務have toと意味の極性が違う。|
|LEAK-12|C1-ENG-G2-F02-Q02 → C1-ENG-G1-F03-Q04|did|shared_general_grammar_rule：did not have toとbut she didを対比し、実際の調理を読む説明。対象問はDid you goへの短い応答。didの代用・時制という一般規則は転移するが、公園の問の固有解答参照ではない。|
|LEAK-13|C1-ENG-G2-F02-Q02 → C1-ENG-G2-F01-Q05|haveto|negated_phrase_substring_general_rule：did not have toが不要を表すと述べる箇所にhave toが含まれる。対象問の肯定义務とはnotの有無で意味が異なる。|
|LEAK-14|C1-ENG-G2-F02-Q03 → C1-ENG-G1-F03-Q04|did|phrase_component_distinct_function：did not have toが不要を表す一部のdidで、着用行動は不明と説明する。対象問の短い肯定応答とは課題が異なる。|
|LEAK-15|C1-ENG-G2-F02-Q03 → C1-ENG-G2-F01-Q05|haveto|negated_phrase_substring_general_rule：制服着用の不要を表すdid not have to内の文字列have to。対象問の提出義務に対する肯定表現の意味を、そのまま記した一致ではない。|
|LEAK-16|C1-ENG-G2-F02-Q04 → C1-ENG-G1-F03-Q04|did|phrase_component_distinct_function：did not have to helpという不要の構文内のdid。対象問の過去疑問への短い応答と異なり、実際の行動は不明という読解をしている。|
|LEAK-17|C1-ENG-G2-F02-Q04 → C1-ENG-G2-F01-Q05|haveto|negated_phrase_substring_general_rule：一致箇所はdid not have to helpで、手伝う必要がなかったという否定全体の説明。対象問の肯定の義務have toとは区別が必要。|
|LEAK-18|C1-ENG-G2-F02-Q05 → C1-ENG-G1-F03-Q04|did|shared_general_grammar_rule：did not have to bringとdid not bringを区別する過去の否定の説明。対象問の肯定の短い返答に共通の助動詞didがあるが、昼食を実際に持参したかを決めないという別の読解条件。|
|LEAK-19|C1-ENG-G2-F02-Q05 → C1-ENG-G2-F01-Q05|haveto|negated_phrase_substring_general_rule：did not have to bringの不要表現にhave toが含まれる。対象問ではnotのない義務の表現を選ぶため、同じ部分文字列を同義とは扱わない。|
|LEAK-20|C1-ENG-G2-F03-Q01 → C1-ENG-G3-F01-Q01|for|shared_preposition_distinct_construction：forの直後に原形borrowを置けないと、目的のto不定詞との誤用対比を説明する。対象問は現在完了の継続期間three yearsの前のforで、後続要素と役割が異なる。|
|LEAK-21|C1-ENG-G2-F03-Q03 → C1-ENG-G3-F01-Q01|for|shared_preposition_distinct_construction：目的句としてfor catchを退ける説明。対象問はfor three yearsという期間表現で、for一般を誤りとしているのではない。|
|LEAK-22|C1-ENG-G2-F03-Q05 → C1-ENG-G3-F01-Q01|for|shared_preposition_distinct_construction：目的を表すfor makeという誤用を退ける。対象問のforはthree yearsという期間の長さを導くため、文法条件が別。|
|LEAK-23|C1-ENG-G3-F02-Q02 → C1-ENG-G1-F03-Q01|made|shared_inflection_spelling_distinct_grammar：自転車を後置修飾する過去分詞madeの説明。対象問はyesterdayに対応するmakeの過去形で、同じ綴りの活用知識は共有するが、過去分詞修飾と過去述語を同じ設問とは扱わない。|
|LEAK-24|C1-ENG-G3-F02-Q03 → C1-ENG-G3-F02-Q01|written|shared_participle_distinct_task：written by YumiがThe storyを説明すると読むためにwrittenに言及する。対象問はa letterを受け身で後置修飾する過去分詞の形の補充。一般的な過去分詞句の例示は共有するが、書かれた対象の読解と形の選択は異なる。|
|LEAK-25|C1-ENG-G3-F03-Q02 → C1-ENG-G3-F03-Q05|that|shared_relative_pronoun_distinct_function：thatはa cameraを受ける関係節の主語でtakesと数を対応させる。対象問のthatはpaintedの目的語で省略可能性を問う。主格と目的格の機能が異なり、単なるthat一致から省略の答えは得られない。|
|LEAK-26|C1-ENG-G3-F03-Q03 → C1-ENG-G3-F03-Q05|that|shared_relative_pronoun_distinct_task：that Emi wroteで主語Emiを読んで書いた人を選ぶ説明。対象問はthat I paintedの目的格関係代名詞の省略で、同じ目的格関係節の一般知識は転移するが、省略条件自体を説明していない。|
|LEAK-27|C1-ENG-G3-F03-Q04 → C1-ENG-G3-F03-Q01|who|shared_relative_pronoun_rule_distinct_task：whoがThe boyを受けhelpedの主語と説明する一般的な人の主格関係代名詞の例。対象問はa friendを受けるwhoの補充。共通規則の学習効果はあるが、助けた人の読解と語の補充では問う箇所が異なる。|
|LEAK-28|C1-ENG-G3-F04-Q05 → C1-ENG-G1-F03-Q04|did|shared_general_grammar_rule：did wentの誤りと直接疑問の語順を退け、間接疑問where they wentを選ぶ説明。対象問は過去疑問へのYes, I didという応答で、didという助動詞の共有。|
|LEAK-29|C1-SOC-G1-F01-Q01 → C1-MAT-G2-F01-Q01, C1-MAT-G2-F02-Q01, C1-MAT-G3-F01-Q01, C1-MAT-G3-F02-Q01, C1-SCI-G1-F01-Q01, C1-SCI-G1-F04-Q05|2|numeric_coincidence_different_quantity_and_units：2は北緯の地点の個数（アとイ）を表す。参照6問の2は連立方程式のx、変化の割合、根号外の係数、二次方程式の大きい解、密度2 g/cm³、伸び2 cm。対象・演算・単位を捨てた数値一致。|
|LEAK-30|C1-SOC-G1-F02-Q02 → C1-MAT-G2-F01-Q01, C1-MAT-G2-F02-Q01, C1-MAT-G3-F01-Q01, C1-MAT-G3-F02-Q01, C1-SCI-G1-F01-Q01, C1-SCI-G1-F04-Q05|2|numeric_coincidence_different_quantity_and_units：2は比較する月の個数（7月と1月）。参照6問の2はx、変化の割合、根号係数、二次方程式の解、密度、伸びであり、月数の2から各固有答えは導かれない。|
|LEAK-31|C1-SOC-G3-F04-Q02 → C1-MAT-G2-F01-Q01, C1-MAT-G2-F02-Q01, C1-MAT-G3-F01-Q01, C1-MAT-G3-F02-Q01, C1-SCI-G1-F01-Q01, C1-SCI-G1-F04-Q05|2|numeric_coincidence_different_quantity_and_units：2は定期購入の「2回目以降」という序数。参照6問の2は数学的な値または密度・伸びで、購入順序を数学・理科の答えとして用いる関係はない。|

## 非numeric近似13ペア

指定13ペアは同じ語義設問定型を共有する一方、対象語と正答の意味が異なる。各ペアの対象を実読して下表の理由で分類した。この13ペアの判断を、候補外を含む全体の意味重複件数には拡張しない。

|候補|ペア|文脈分類|
|---|---|---|
|ND-N01|C1-JPN-G1-F01-Q01 / C1-JPN-G1-F01-Q02|観察は対象を詳しく見る行為、推測は既知の事実から未知を考える行為。関連する調べ方でも別の語義であり、同義の問いの向きを逆にした組ではない。|
|ND-N02|C1-JPN-G1-F01-Q01 / C1-JPN-G1-F01-Q03|観察は詳しく見る行為、要約は話や文章の要点の選択と短縮。問う対象と判断に必要な語義が異なる。|
|ND-N03|C1-JPN-G1-F01-Q01 / C1-JPN-G1-F01-Q04|観察は詳しく見る行為、分類は共通特徴を基準に群分けする行為。共通の設問定型による近似。|
|ND-N04|C1-JPN-G1-F01-Q01 / C1-JPN-G1-F01-Q05|観察は詳しく見る行為、比較は複数の物事を照合して共通点・相違点を調べる行為。観察結果を比較できても同義ではない。|
|ND-N05|C1-JPN-G1-F01-Q02 / C1-JPN-G1-F01-Q03|推測は既知から未知を考える行為、要約は既存の話や文章を要点を保って短くする行為。独立した対象語の語義を問う。|
|ND-N06|C1-JPN-G1-F01-Q02 / C1-JPN-G1-F01-Q04|推測は既知から未知を考える行為、分類は共通特徴で群を作る行為。思考を伴う点が共通しても同義ではない。|
|ND-N07|C1-JPN-G1-F01-Q02 / C1-JPN-G1-F01-Q05|推測は未知の内容の導出、比較は複数対象の共通点・相違点の調査。比較を推測の材料にできても必要な語義は異なる。|
|ND-N08|C1-JPN-G1-F01-Q03 / C1-JPN-G1-F01-Q04|要約は要点の選択と短縮、分類は共通特徴による群分け。文章の整理に使う行為でも別技能。|
|ND-N09|C1-JPN-G1-F01-Q03 / C1-JPN-G1-F01-Q05|要約は話や文章を短くまとめる行為、比較は物事を照合して共通点・相違点を調べる行為。正答の内容が異なる。|
|ND-N10|C1-JPN-G1-F01-Q04 / C1-JPN-G1-F01-Q05|分類は特徴ごとの群分け、比較は対象間の共通点・相違点の調査。分類に比較が役立つ場合でも同義の逆問ではない。|
|ND-N11|C1-JPN-G3-F01-Q01 / C1-JPN-G3-F01-Q03|相対的は他との関係・比較に依存して定まる性質、普遍的は対象範囲全体に共通する性質。二つの異なる概念を同じ設問定型で問う。|
|ND-N12|C1-JPN-G3-F01-Q01 / C1-JPN-G3-F01-Q04|相対的は関係・比較への依存、暫定的は正式決定までの仮決定。判断の相対性と決定の確定度は別の概念。|
|ND-N13|C1-JPN-G3-F01-Q03 / C1-JPN-G3-F01-Q04|普遍的は対象範囲の全体に共通して成り立つ性質、暫定的は正式決定まで仮に定める性質。範囲の共通性と仮決定を区別している。|

## 旧文候補6件

|候補|ID・記録欄|現在の本文を読んだ分類|
|---|---|---|
|OLD-01|C1-JPN-G2-F04-Q05 / correct_answer|候補のfieldはcorrect_answerだが、最終正本の同フィールドに「どちらかといえば」はない。self_audit.eに「旧稿の…では…弱まる反例」と撤回理由を記録している。生徒用の設問・選択肢・正答・解説は、近道という捉え方を退け遠回りと捉える方が適切とする文脈機能を直接示す。|
|OLD-02|C1-MAT-G1-F04-Q01 / self_audit.f|一致した候補文字列そのものは「第2文で三角形の半分の欠落、第3文で柱の高さの欠落と量の違いを説明する。」という自己点検要約であり、現解説の第2・第3文と対応する。誤った旧説明の残存とは分類しない。同じself_audit.fの後続文は、初稿の「二つの三角柱で直方体」という確認方法を撤回した履歴を明記している。生徒用解説の確認方法は同じ底辺・高さの長方形との面積比較である。|
|OLD-03|C1-MAT-G1-F04-Q02 / self_audit.f|一致した候補文字列そのものは「第2文で三角形の半分の欠落、第3文で柱の高さの欠落と量の違いを説明する。」という自己点検要約であり、現解説の第2・第3文と対応する。誤った旧説明の残存とは分類しない。同じself_audit.fの後続文は、初稿の「二つの三角柱で直方体」という確認方法を撤回した履歴を明記している。生徒用解説の確認方法は同じ底辺・高さの長方形との面積比較である。|
|OLD-04|C1-MAT-G1-F04-Q03 / self_audit.f|一致した候補文字列そのものは「第2文で三角形の半分の欠落、第3文で柱の高さの欠落と量の違いを説明する。」という自己点検要約であり、現解説の第2・第3文と対応する。誤った旧説明の残存とは分類しない。同じself_audit.fの後続文は、初稿の「二つの三角柱で直方体」という確認方法を撤回した履歴を明記している。生徒用解説の確認方法は同じ底辺・高さの長方形との面積比較である。|
|OLD-05|C1-MAT-G1-F04-Q04 / self_audit.f|一致した候補文字列そのものは「第2文で三角形の半分の欠落、第3文で柱の高さの欠落と量の違いを説明する。」という自己点検要約であり、現解説の第2・第3文と対応する。誤った旧説明の残存とは分類しない。同じself_audit.fの後続文は、初稿の「二つの三角柱で直方体」という確認方法を撤回した履歴を明記している。生徒用解説の確認方法は同じ底辺・高さの長方形との面積比較である。|
|OLD-06|C1-MAT-G1-F04-Q05 / self_audit.f|一致した候補文字列そのものは「第2文で三角形の半分の欠落、第3文で柱の高さの欠落と量の違いを説明する。」という自己点検要約であり、現解説の第2・第3文と対応する。誤った旧説明の残存とは分類しない。同じself_audit.fの後続文は、初稿の「二つの三角柱で直方体」という確認方法を撤回した履歴を明記している。生徒用解説の確認方法は同じ底辺・高さの長方形との面積比較である。|

OLD-01の`field=correct_answer`は元のauthor change記録の欄名であり、現在の文字列所在ではない。抽出実装（`verify.py` 267–280行）は変更前文字列を設問JSON全体から探す。最終正本では「どちらかといえば」は`self_audit.e`の撤回履歴にある。数学5件の一致文は現解説第2・3文に対応する自己点検要約であり、後続の旧確認方法の撤回履歴とは分けた。

## 実読IDと範囲

以下の51IDでprompt・choices・correct_answer・explanationを新規実読した。旧文6件では当該self_audit欄も実読した。

- `C1-ENG-G1-F03-Q01`
- `C1-ENG-G1-F03-Q02`
- `C1-ENG-G1-F03-Q03`
- `C1-ENG-G1-F03-Q04`
- `C1-ENG-G1-F04-Q03`
- `C1-ENG-G2-F01-Q01`
- `C1-ENG-G2-F01-Q02`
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

## 限界

- 対象は機械が抽出した漏れ31件・非numeric近似13ペア・旧文6件とその参照先の文脈確認。残る249問の全文意味監査や候補外の全組合せの意味重複探索は実施していない。
- 一般規則を説明すれば関連問題を解く学習効果は生じる。本分類はその転移を、他問の固有情報や固有解答の引用と区別している。
- 153のdeclared_numeric_drill近似ペアは今回の13ペア個別分類の対象外。機械上の分類だけで内容を承認しない。
- 生徒用本文としてprompt/choices/correct_answer/explanationと制作履歴self_auditをJSON上で区別した。表示・書き出し経路はここでは検証していない。
- これはClaude監査ではなく、全問合格、全体の意味重複件数、答え漏れの完全な有無を判定する記録ではない。

本担当はレポート2点のみを作成し、正本・原稿・コードを変更していない。
