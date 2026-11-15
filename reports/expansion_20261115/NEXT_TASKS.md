# 次に触る範囲と残件

今回6小単元・150問を補強した。下表の25問は新設時の最低目標で、完全収録に必要な確定総数ではない。学校の範囲表・教科書本文・巻末索引と照合して配分を確定する。

|範囲|今回の状態／次の内容|追加目標・残数|次のファイル|
|---|---|---:|---|
|既存組み合わせ問題|静電気・細胞・電気分解・進化31問を精査・修正。他の対象語一致の手がかりが残る|165問の全IDをchoices_remaining165.csvに記録|data/coverage_repair/choice_review_corrections.jsonへ次の監査済み分を追加|
|中1国語・詩|独自短詩9篇25問。直喩を正答として選ぶ演習、創作・自由記述の根拠説明を補う|25|data/coverage_repair/japanese_poetry.json（増補）または新規記述教材|
|中1国語・古典|採択版本文に基づく人物・場面・叙述|25|data/coverage_repair/japanese_classics_g1.json（新規）|
|中3国語・古典|和歌の背景と解釈、本文の根拠|25|data/coverage_repair/japanese_classics.json（新規）|
|国語漢字・語彙|光村巻末漢字一覧と第10稿500語の掲載・新出学年|資料待ち・未算定|data/v10/questions.json（固定SHAから復元）、語彙メタデータ|
|中1英語|短文読解25問追加済み。自由英作文・口頭応答の評価|25|data/coverage_repair/english_reading_g1.jsonの補強／新規発信教材|
|中2英語|複数文のメール、意見と理由、応答|25|data/coverage_repair/english_reading_g2.json（新規）|
|中3英語|分詞25問追加済み。長い本文の意見比較や英作文は別途|25|data/coverage_repair/english_reading_g3.json（新規）|
|中1数学|円柱・円錐の表面積・展開図・作図|25|data/coverage_repair/math_solid_figures.json（新規）|
|中3数学|平方根の±、近似、有理化|25|data/coverage_repair/math_roots.json（新規）|
|中3数学|標本抽出の偏り、調査方法の妥当性|25|data/coverage_repair/math_sampling.json（新規）|
|中1社会|雨温図・生活文化・世界文明比較|25|data/coverage_repair/social_geography_sources.json（新規）|
|中2社会|ルネサンス・宗教改革・市民革命・産業革命の資料|25|data/coverage_repair/social_world_history.json（新規）|
|中3社会|消費者25問追加済み。需要・供給、企業・労働、国際経済資料|25|data/coverage_repair/social_economic_sources.json（新規）|
|中1理科|プレート・断層・褶曲の資料|25|data/coverage_repair/science_earth.json（新規）|
|中2理科|熱の出入り25問追加済み。炭酸水素Naの熱分解実験は別途|25|data/coverage_repair/science_decomposition.json（新規）|
|中3理科|太陽表面・黒点の観察|25|data/coverage_repair/science_sun.json（新規）|

各範囲の実問題数と根拠はcoverage_matrix.csvと各教科レビューを参照。全既存8,848問の全件内容監査、既存教材との意味重複の全件照合、実生徒・iPhone実機の試用も未完了。今回の精査済みは追加150問と修正31問であり、全9千問近くの正誤保証ではない。
