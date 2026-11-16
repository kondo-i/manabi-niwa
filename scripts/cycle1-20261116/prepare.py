#!/usr/bin/env python3
"""Assemble draft-only Cycle 1 materials. Outputs default to a new temp directory.

No app file is imported or changed. This is a producer, not a content verdict.
"""
import argparse
import copy
import csv
import hashlib
import json
from pathlib import Path
import random
import tempfile

ROOT = Path(__file__).resolve().parents[2]
SUBJECTS = ("japanese", "math", "english", "science", "social")
LABELS = dict(zip(SUBJECTS, ("国語", "数学", "英語", "理科", "社会")))
BASE = "ba1c965789f0c1785b452e0988bcd644e10bb92c"
MISSING = {"$field_absent": True}

def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def dump_csv(path, questions):
    """Each nonempty cell is one JSON value; an empty cell is an absent key."""
    fields = sorted(set().union(*(q.keys() for q in questions)))
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for q in questions:
            writer.writerow({key: json.dumps(q[key], ensure_ascii=False, separators=(",", ":"), allow_nan=False)
                             if key in q else "" for key in fields})

def periods(sequence, repetitions=3):
    matches = []
    for width in range(1, 6):
        for start in range(len(sequence) - repetitions * width + 1):
            block = sequence[start:start+width]
            if all(sequence[start+j*width:start+(j+1)*width] == block for j in range(1, repetitions)):
                matches.append({"start": start, "width": width, "repetitions": repetitions,
                                "pattern": block})
    return matches

def selected_ids(questions):
    chosen = {q["id"] for q in questions if q["variant_index"] <= 2}
    rest = [q for q in questions if q["id"] not in chosen]
    # Remaining concerns first, then seeded random selection without replacement.
    rng = random.Random("manabi-cycle1-risk-sample-v1-" + questions[0]["subject"])
    rng.shuffle(rest)
    focus = {"C1-JPN-G1-F02-Q04", "C1-JPN-G2-F03-Q03", "C1-JPN-G2-F04-Q05",
             "C1-JPN-G3-F01-Q03", "C1-JPN-G3-F03-Q05", "C1-JPN-G3-F04-Q05",
             "C1-ENG-G3-F02-Q04", "C1-ENG-G3-F03-Q03", "C1-ENG-G2-F01-Q05", "C1-SOC-G1-F04-Q04"}
    rest.sort(key=lambda q: (q["id"] not in focus, not bool(q["self_audit"].get("remaining_concerns")),
                             not bool(q["self_audit"].get("counterexample_found"))))
    extra = 6 if questions[0]["subject"] == "japanese" else 4
    chosen.update(q["id"] for q in rest[:extra])
    assert len(chosen) == 24 + extra
    return chosen

def randomize(questions, selected, prefix=None):
    """Seeded constrained random draw, not a rotating answer schedule.

    Balance each subject at 20/20/20 and reject three consecutive repetitions
    of periods 1..5, in both corpus and packet order. This is not a proof that
    answer positions cannot be guessed; metrics and the seed are disclosed.
    """
    rng = random.Random("manabi-cycle1-option-order-v1-" + questions[0]["subject"])
    prefix = prefix or []
    for attempt in range(10000):
        counts = [20, 20, 20]
        seq, packet_seq = [], []
        for q in questions:
            candidates = [index for index in range(3) if counts[index]]
            rng.shuffle(candidates)
            viable = []
            for index in candidates:
                a, b = prefix + seq + [index], packet_seq + [index] if q["id"] in selected else packet_seq
                if not periods(a[-15:]) and not periods(b[-15:]):
                    viable.append(index)
            if not viable:
                break
            index = rng.choices(viable, weights=[counts[x] for x in viable])[0]
            counts[index] -= 1
            seq.append(index)
            if q["id"] in selected:
                packet_seq.append(index)
        if len(seq) == len(questions):
            break
    else:
        raise RuntimeError("Could not produce disclosed constrained random order")
    for q, target in zip(questions, seq):
        old_correct = q["answer"]
        wrong = [x for x in range(3) if x != old_correct]
        rng.shuffle(wrong)
        order = wrong[:]
        order.insert(target, old_correct)
        remap = {old: new for new, old in enumerate(order)}
        q["choices"] = [q["choices"][old] for old in order]
        q["answer"] = target
        for record in q["misconceptions"]:
            record["choice_index"] = remap[record["choice_index"]]
        for record in q["self_audit"]["b"]:
            record["choice_index"] = remap[record["choice_index"]]
        q["claude_audit_status"] = "selected_pending" if q["id"] in selected else "not_submitted"
    return {"seed": "manabi-cycle1-option-order-v1-" + questions[0]["subject"],
            "attempt": attempt + 1, "counts": [seq.count(x) for x in range(3)],
            "period_detector": "period 1..5 repeated at least three consecutive times",
            "periods_in_subject": periods(seq), "periods_in_packet": periods(packet_seq),
            "prior_subject_suffix": prefix, "periods_including_boundary": periods(prefix + seq)}

def render_pack(subject, questions, families, sha, output):
    packet = [q for q in questions if q["subject"] == subject and q["claude_audit_status"] == "selected_pending"]
    extra = len(packet) - 24
    lines = [f"# 監査パック{SUBJECTS.index(subject)+1}：{LABELS[subject]} {len(packet)}問", "",
        "リポジトリ: kondo-i/manabi-niwa", "ブランチ: draft/cycle1-20261116",
        f"対象完全SHA: {sha}", f"比較元: {BASE}", "",
        "これは未監査の制作ドラフトです。全問unaudited、Claude監査済み0問。main・配信アプリには投入していません。",
        f"新規12ファミリーの先頭2問ずつ24問と、残る36問から{extra}問（{extra/36:.2%}）を抽出しました。選外{60-len(packet)}問も未監査です。",
        "選択肢記号A/B/Cはこの監査資料用です。将来のアプリ投入時には選択肢順を変更するため、解説中の位置には依存しません。",
        "学年は制作上の配置です。採択教科書の掲載語・新出学年との完全対応を確認した資料ではありません。", "",
        "## Claudeへの依頼", "",
        "各問、まず設問と全選択肢から自分で答えを決め、その後に登録正答・解説と照合してください。正答の一意性、条件不足、解説の一致、日本語・英文の自然さ、推測の手がかり、中学生への適合を確認してください。外部資料は実際に確認したURLだけを報告してください。ChatGPTの自己点検をClaudeの判定として継承しないでください。",
        f"出力の先頭に監査済み・未監査の問数と全体判定（修正必要／条件付き採用可／今回の確認範囲では指摘なし）を記載してください。全{len(packet)}IDについて「ID／Claudeが選んだ正答／判定」の表を作ってください。指摘のある問は、重要度P1（誤り・複数正解）／P2（意味競合・推測の手がかり）／P3（表現）、反例、修正一式（設問・全選択肢・正答・解説）、修正後の確認点を示してください。出力が途切れる場合は監査済みIDと未監査IDを明記してください。",
        "P1/P2が出たファミリーは選外を含む5問を作り直して再提出します。現時点で凍結した問題はありません。", "",
        "## 重点", ""]
    if subject == "japanese":
        lines += [f"全{len(packet)}問が高リスクです。誤答の意味を対象語へ当てても通らないか、場面が上位語や下位語にも当てはまらないか、名詞定義の『〜を指すこと』で意味が行為にずれないか、同じ型にそろえた選択肢に逆向きの手がかりがないかを優先してください。ふりがなは付けません。"]
    elif subject == "english":
        lines += ["不必要と禁止、didn't have toから実行の有無を断定しないこと、must/have toの別解、比較範囲、期限・条件、和訳と英文の対応を優先してください。"]
    elif subject == "social":
        lines += ["学習用要約と架空資料の表示、資料から言える範囲、因果の飛躍、他問の年・事柄の答え漏れを優先してください。URLの存在・本文取得・解答照合を区別してください。"]
    else:
        lines += ["独立oracleの計算一致を内容合格とは扱わず、条件・単位・区間・対象、誤概念から作った誤答、別解を優先してください。数値違いの各5問はドリル群として申告しています。"]
    for q in packet:
        concerns = q["self_audit"].get("remaining_concerns", [])
        if concerns:
            lines.append(f"- {q['id']}: " + "／".join(concerns))
    lines += ["", "## 問題本文", ""]
    for q in packet:
        lines += [f"### {q['id']}｜中{q['grade']}｜{q['unit']}",
                  f"技能: {q['skill']}／ファミリー: {q['family_id']}", "", q["prompt"], ""]
        lines += [f"{chr(65+i)}. {choice}" for i, choice in enumerate(q["choices"])]
        lines += ["", f"登録正答: {chr(65+q['answer'])}（{q['correct_answer']}）",
                  "解説: " + q["explanation"]]
        figures = {key: value for key, value in q.items() if any(x in key.lower() for x in ("svg", "figure", "diagram"))}
        lines += ["図ソース: " + (json.dumps(figures, ensure_ascii=False) if figures else "なし（提示資料は問題文中に全文収録）")]
        for source in q.get("sources", []):
            lines.append(f"出典確認: {source['retrieval']}｜{source['url']}｜{source['locator']}｜{source['scope']}")
        lines.append("")
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, default=ROOT / "data/cycle1-20261116")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--blind-results", type=Path)
    parser.add_argument("--sha", default="SOURCE_SHA_TO_BE_RESOLVED_AFTER_COMMIT")
    args = parser.parse_args()
    output = args.output_dir or Path(tempfile.mkdtemp(prefix="manabi-cycle1-prepare-"))
    output.mkdir(parents=True, exist_ok=True)
    all_questions, all_families, ordering = [], [], {}
    for subject in SUBJECTS:
        questions = copy.deepcopy(json.loads((args.source_dir / f"{subject}.json").read_text(encoding="utf-8")))
        questions.sort(key=lambda q: q["id"])
        assert len(questions) == 60 and all(q["subject"] == subject for q in questions)
        families = json.loads((args.source_dir / f"families_{subject}.json").read_text(encoding="utf-8"))
        assert len(families) == 12
        ordering[subject] = randomize(questions, selected_ids(questions), [q["answer"] for q in all_questions[-14:]])
        if args.blind_results:
            records = json.loads((args.blind_results / f"blind_{subject}.json").read_text(encoding="utf-8"))
            blind = {r["id"]: r for r in records}
            assert len(records) == len(blind) == 60 and set(blind) == {q["id"] for q in questions}, "Incomplete/duplicate hidden-answer records"
            for q in questions:
                record = blind[q["id"]]
                view = {"id": q["id"], "prompt": q["prompt"], "choices": sorted(q["choices"])}
                digest = hashlib.sha256(json.dumps(view, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
                assert record["input_sha256"] == digest, "Hidden-answer input changed after solve: " + q["id"]
                q["self_audit"]["author_solve"] = q["self_audit"]["a"]
                q["self_audit"]["a"] = {"solved_answer": record["chosen_answer"],
                    "method": "Fresh-context ChatGPT solver received id/prompt/choices only; not Claude audit",
                    "blind_record": record, "matches_registered": record["chosen_answer"] == q["correct_answer"]}
        all_questions.extend(questions)
        all_families.extend(families)
        write_json(output / f"blind_input_{subject}.json", [{k: q[k] for k in ("id", "prompt", "choices")} for q in questions])
    write_json(output / "questions.json", all_questions)
    dump_csv(output / "questions.csv", all_questions)
    write_json(output / "families.json", all_families)
    write_json(output / "option_order.json", ordering)
    write_json(output / "selection.json", {subject: [q["id"] for q in all_questions if q["subject"] == subject and q["claude_audit_status"] == "selected_pending"] for subject in SUBJECTS})
    changes = [{"id": q["id"], "field": field, "before": MISSING,
                "after": value, "reason": "New draft-only Cycle 1 question; no pre-existing C1 ID at comparison base"}
               for q in all_questions for field, value in q.items()]
    write_json(output / "changes.json", changes)
    dump_csv(output / "changes.csv", changes)
    coverage = []
    for subject in SUBJECTS:
        for grade in (1, 2, 3):
            qs = [q for q in all_questions if q["subject"] == subject and q["grade"] == grade]
            fs = [f for f in all_families if f["subject"] == subject and f["grade"] == grade]
            coverage.append({"subject": subject, "grade": grade, "family_count": len(fs),
                "question_count": len(qs), "claude_reviewed": 0, "claude_reviewed_rate": 0,
                "oracle_count": sum(q["oracle"]["kind"] != "none" for q in qs),
                "units": [f["unit"] for f in fs], "scope": "Curriculum-based production map, not full textbook coverage"})
    write_json(output / "coverage.json", coverage)
    dump_csv(output / "coverage.csv", coverage)
    blueprint = ["# 問題ファミリー設計表", "", "制作用の配置です。学習指導要領全体や採択教科書の完全対応表ではありません。", "",
        "|教科|学年|単元|技能|ファミリーID|問数|oracle|リスク|", "|---|---:|---|---|---|---:|---|---|"]
    for family in all_families:
        blueprint.append(f"|{LABELS[family['subject']]}|{family['grade']}|{family['unit']}|{family['skill']}|{family['family_id']}|5|{family['oracle_kind']}|{family['risk']}|")
    (output / "family_design.md").write_text("\n".join(blueprint)+"\n", encoding="utf-8")
    matrix = ["# 制作用網羅表", "", "各セルのClaude監査済み率は0%。既存アプリ全体の収録率ではありません。", "",
        "|教科|学年|ファミリー数|問題数|Claude監査済み率|oracle問数|今回扱った内容|", "|---|---:|---:|---:|---:|---:|---|"]
    for cell in coverage:
        matrix.append(f"|{LABELS[cell['subject']]}|{cell['grade']}|{cell['family_count']}|{cell['question_count']}|0%|{cell['oracle_count']}|{'／'.join(cell['units'])}|")
    (output / "coverage.md").write_text("\n".join(matrix)+"\n", encoding="utf-8")
    backlog = [{"family_id": f["family_id"], "subject": f["subject"], "grade": f["grade"], "unit": f["unit"],
        "draft_questions": len([q for q in all_questions if q["family_id"] == f["family_id"]]),
        "claude_reviewed": 0, "target_if_registered_as_one_new_unit": 25,
        "additional_drafts_if_family_alone_becomes_unit": 20,
        "next_file": f"data/cycle1-20261116/{f['subject']}.json",
        "scope": "Hypothetical new-unit registration only; existing app unit coverage not checked; do not treat as measured app shortage"}
        for f in all_families]
    write_json(output / "next_work.json", backlog)
    dump_csv(output / "next_work.csv", backlog)
    teacher = ["# 教員用：サイクル1の問題・正答・解説", "", "全問unaudited。授業やアプリへの投入を承認した資料ではありません。", ""]
    for q in all_questions:
        teacher.extend([f"## {q['id']}｜{LABELS[q['subject']]} 中{q['grade']}｜{q['unit']}", q["prompt"],
            *[f"{chr(65+i)}. {v}" for i,v in enumerate(q["choices"])],
            f"正答: {chr(65+q['answer'])} {q['correct_answer']}", "解説: " + q["explanation"], ""])
    (output / "teacher_answers.md").write_text("\n".join(teacher)+"\n", encoding="utf-8")
    for subject in SUBJECTS:
        render_pack(subject, all_questions, all_families, args.sha, output / f"pack{SUBJECTS.index(subject)+1}_{subject}.md")
    manifest = {"repository": "kondo-i/manabi-niwa", "branch": "draft/cycle1-20261116", "comparison_base": BASE,
        "question_count": len(all_questions), "family_count": len(all_families),
        "sha256_questions": hashlib.sha256((output / "questions.json").read_bytes()).hexdigest(),
        "sample_count": sum(q["claude_audit_status"] == "selected_pending" for q in all_questions),
        "claude_reviewed": 0, "app_integration": False, "publishing": False,
        "source_inputs_sha256": {name: hashlib.sha256((args.source_dir / name).read_bytes()).hexdigest()
            for subject in SUBJECTS for name in (f"{subject}.json", f"families_{subject}.json", f"author_changes_{subject}.json")},
        "csv_contract": "Each nonempty cell is JSON; empty means absent field, null is literal null"}
    write_json(output / "manifest.json", manifest)
    print(json.dumps({"output_dir": str(output), **manifest}, ensure_ascii=False))

if __name__ == "__main__":
    main()
