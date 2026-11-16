#!/usr/bin/env python3
"""Read-only gates for Cycle 1. Reports default to a NEW temporary directory.

PASS means structural/arithmetic checks only. Heuristic candidates and human
content checks are reported separately, never converted to Claude approvals.
"""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path
import re
import tempfile
import unicodedata

from oracle import validate_question
from prepare import MISSING, ROOT, SUBJECTS, periods, write_json

def exact_json(a, b):
    """Unlike Python ==, distinguish booleans from numbers at every depth."""
    encode = lambda obj: json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return encode(a) == encode(b)

def normalized(text):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", text)).lower()

def structure(text):
    return re.sub(r"[+−-]?\d+(?:[.,/]\d+)*", "#", normalized(text))

def ngrams(text):
    value = normalized(text)
    return {value[i:i+3] for i in range(max(0, len(value)-2))}

def read_csv(path):
    values, cells, missing = [], 0, 0
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames
        if not fields or any(not key for key in fields) or len(fields) != len(set(fields)):
            raise ValueError("CSV headers must be nonempty and unique")
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError("CSV row column count differs from header")
            obj = {}
            for key, value in row.items():
                if value == "":
                    missing += 1
                else:
                    obj[key] = json.loads(value)
                    cells += 1
            values.append(obj)
    return values, {"rows": len(values), "columns": len(fields), "json_cells": cells,
                    "absent_field_cells": missing,
                    "json_null_cells": sum(v is None for obj in values for v in obj.values()),
                    "empty_string_values": sum(v == "" for obj in values for v in obj.values() if isinstance(v, str))}

def option_form(q, value):
    if q["semantic_class"] == "numeric":
        return "number_with_unit"
    if value.endswith("こと"):
        return "definition_こと"
    if re.search(r"[。.!?]$", value):
        return "sentence_terminal"
    if q["subject"] == "english":
        return "english_sentence" if " " in value else "english_word"
    return "phrase"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data/cycle1-20261116/final")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--author-changes-dir", type=Path, default=ROOT / "data/cycle1-20261116")
    args = parser.parse_args()
    output = args.output_dir or Path(tempfile.mkdtemp(prefix="manabi-cycle1-verify-"))
    output.mkdir(parents=True, exist_ok=True)
    # Even explicit outputs may not overwrite tracked files.
    import subprocess
    tracked = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout.decode().split("\0")
    tracked_paths = {(ROOT / name).resolve() for name in tracked if name}
    for name in ("machine_results.json", "near_duplicates.json", "answer_leak_candidates.json", "old_definition_candidates.json"):
        if (output / name).resolve() in tracked_paths:
            raise SystemExit("Refusing to overwrite a tracked report; use a fresh output directory")
    questions = json.loads((args.data_dir / "questions.json").read_text(encoding="utf-8"))
    families = json.loads((args.data_dir / "families.json").read_text(encoding="utf-8"))
    changes = json.loads((args.data_dir / "changes.json").read_text(encoding="utf-8"))
    failures, warnings = [], []
    def require(ok, text):
        if not ok:
            failures.append(text)
    subject_counts = Counter(q["subject"] for q in questions)
    cells = Counter((q["subject"], q["grade"]) for q in questions)
    by_id = {q["id"]: q for q in questions}
    require(len(questions) == 300, "Expected 300 questions")
    require(len(by_id) == len(questions), "Question IDs are not unique")
    require(all(subject_counts[s] == 60 for s in SUBJECTS), "Expected 60 questions per subject")
    require(all(cells[s, g] == 20 for s in SUBJECTS for g in (1, 2, 3)), "Expected 20 in each grade/subject cell")
    by_family = defaultdict(list)
    choice_duplicates = answer_errors = misconception_errors = 0
    self_audit_incomplete, blind_mismatch, blind_missing, blind_objections = [], [], [], []
    correct_longest, correct_unique_longest, length_band_outliers, form_mismatches = [], [], [], []
    qualifier_counts = defaultdict(lambda: {"correct": 0, "wrong": 0, "correct_ids": [], "wrong_ids": []})
    qualifiers = ("必ず", "すべて", "全て", "だけ", "全員", "常に", "always", "only", "all", "never", "every")
    counterexamples, fixed, remaining = [], [], []
    source_states = Counter()
    source_urls = defaultdict(set)
    for q in questions:
        for field in ("id", "prompt", "correct_answer", "explanation", "unit", "skill"):
            require(isinstance(q.get(field), str) and bool(q[field].strip()), q.get("id", "?") + ": empty/non-string " + field)
        by_family[q["family_id"]].append(q)
        choices = q["choices"]
        require(all(isinstance(value, str) and bool(value.strip()) for value in choices), q["id"] + ": empty/non-string choice")
        if len(choices) != 3 or len({normalized(x) for x in choices}) != 3:
            choice_duplicates += 1
        if not isinstance(q["answer"], int) or isinstance(q["answer"], bool) or not 0 <= q["answer"] < 3 or q["correct_answer"] != choices[q["answer"]]:
            answer_errors += 1
        wrong = set(range(3)) - {q["answer"]}
        if len(q["misconceptions"]) != 2 or {m["choice_index"] for m in q["misconceptions"]} != wrong or any(not m.get("tag") or not m.get("reason") for m in q["misconceptions"]):
            misconception_errors += 1
        audit = q.get("self_audit", {})
        if not all(audit.get(k) for k in "abcdef") or {b["choice_index"] for b in audit.get("b", [])} != wrong:
            self_audit_incomplete.append(q["id"])
        if "blind_record" not in audit.get("a", {}):
            blind_missing.append(q["id"])
        elif audit["a"].get("solved_answer") != q["correct_answer"] or audit["a"].get("matches_registered") is not True:
            blind_mismatch.append(q["id"])
        if "blind_record" in audit.get("a", {}):
            record = audit["a"]["blind_record"]
            view = {"id": q["id"], "prompt": q["prompt"], "choices": sorted(q["choices"])}
            digest = hashlib.sha256(json.dumps(view, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            require(bool(record) and record.get("id") == q["id"] and
                    isinstance(record.get("rationale"), str) and bool(record["rationale"].strip()) and
                    record.get("chosen_answer") == audit["a"].get("solved_answer") and
                    record.get("input_sha256") == digest,
                    q["id"] + ": hidden-answer record ID/answer/input digest differs")
            if record.get("other_correct_options") or record.get("missing_conditions"):
                blind_objections.append({"id": q["id"], "record": record})
        if audit.get("counterexample_found"):
            counterexamples.append(q["id"])
        if audit.get("fixed"):
            fixed.append(q["id"])
        if audit.get("remaining_concerns"):
            remaining.append({"id": q["id"], "concerns": audit["remaining_concerns"]})
        lengths = [len(normalized(value)) for value in choices]
        if lengths[q["answer"]] == max(lengths):
            correct_longest.append(q["id"])
        if lengths[q["answer"]] > max(lengths[index] for index in wrong):
            correct_unique_longest.append(q["id"])
        if max(lengths) > max(2 * min(lengths), min(lengths) + 8):
            length_band_outliers.append({"id": q["id"], "lengths": lengths})
        forms = [option_form(q, value) for value in choices]
        if len(set(forms)) != 1:
            form_mismatches.append({"id": q["id"], "forms": forms})
        for term in qualifiers:
            for index, text in enumerate(choices):
                found = re.search(r"\b" + term + r"\b", text, re.I) if term.isascii() else term in text
                if found:
                    kind = "correct" if index == q["answer"] else "wrong"
                    qualifier_counts[term][kind] += 1
                    qualifier_counts[term][kind + "_ids"].append(q["id"])
        for source in q.get("sources", []):
            source_states[source["retrieval"]] += 1
            source_urls[source["retrieval"]].add(source["url"])
        require(q["status"] == "unaudited" and q["freeze_status"] == "not_frozen", q["id"] + ": not draft-only")
    require(choice_duplicates == 0, f"{choice_duplicates} invalid/duplicate choice sets")
    require(answer_errors == 0, f"{answer_errors} answer index/text errors")
    require(misconception_errors == 0, f"{misconception_errors} misconception mapping errors")
    require(not self_audit_incomplete, "Incomplete self-audit fields: " + ",".join(self_audit_incomplete))
    require(not blind_missing, "Missing hidden-answer solve: " + ",".join(blind_missing))
    require(not blind_mismatch, "Hidden-answer solve mismatch: " + ",".join(blind_mismatch))
    require(not blind_objections, "Unresolved hidden-answer objections: " + ",".join(r["id"] for r in blind_objections))
    require(len(families) == 60 and len(by_family) == 60, "Expected 60 families")
    require(all(len(v) == 5 for v in by_family.values()), "Expected five per family")
    require({f["family_id"] for f in families} == set(by_family), "Family metadata differs from questions")
    for family in families:
        members = by_family[family["family_id"]]
        require(family["question_count"] == len(members) <= 8, family["family_id"] + ": declared family size differs/exceeds template cap")
        require(all(all(q[key] == family[key] for key in ("subject", "grade", "unit", "skill")) for q in members),
                family["family_id"] + ": grade/unit/skill metadata differs")
        require(all(q["oracle"]["kind"] == family["oracle_kind"] for q in members),
                family["family_id"] + ": oracle kind differs from family")
    csv_values, csv_metrics = read_csv(args.data_dir / "questions.csv")
    require(exact_json(csv_values, questions), "JSON/CSV full-field values or types differ")
    change_csv, change_csv_metrics = read_csv(args.data_dir / "changes.csv")
    require(exact_json(change_csv, changes), "Changes JSON/CSV values or types differ")
    expected_changes = {(q["id"], key): value for q in questions for key, value in q.items()}
    change_keys = [(change["id"], change["field"]) for change in changes]
    require(len(change_keys) == len(set(change_keys)), "Duplicate field changes")
    require(set(change_keys) == set(expected_changes), "Field change table missing/extra rows")
    change_before_errors = sum(not exact_json(c["before"], MISSING) for c in changes)
    change_after_errors = sum(not exact_json(expected_changes.get((c["id"], c["field"]), MISSING), c["after"]) for c in changes)
    require(not change_before_errors and not change_after_errors, "Field change table before/after mismatch")
    positional = {}
    all_position_periods = periods([q["answer"] for q in questions])
    require(not all_position_periods, "Repeated-position pattern across the full corpus")
    for subject in SUBJECTS:
        qs = [q for q in questions if q["subject"] == subject]
        packet = [q for q in qs if q["claude_audit_status"] == "selected_pending"]
        seq, packseq = [q["answer"] for q in qs], [q["answer"] for q in packet]
        positional[subject] = {"counts": [seq.count(i) for i in range(3)],
            "periods_1_to_5": periods(seq), "packet_counts": [packseq.count(i) for i in range(3)],
            "packet_periods_1_to_5": periods(packseq)}
        require(len(packet) == (30 if subject == "japanese" else 28), subject + ": sample size differs")
        require(all(q["claude_audit_status"] == "selected_pending" for q in qs if q["variant_index"] <= 2), subject + ": missing first two per family")
        require(not periods(seq) and not periods(packseq), subject + ": repeated-position pattern detected")
    normalized_groups, structure_groups = defaultdict(list), defaultdict(list)
    for q in questions:
        normalized_groups[normalized(q["prompt"])].append(q["id"])
        structure_groups[structure(q["prompt"])].append(q["id"])
    exact_duplicates = [ids for ids in normalized_groups.values() if len(ids) > 1]
    structural_duplicates = [ids for ids in structure_groups.values() if len(ids) > 1]
    require(not exact_duplicates, "Normalized prompt duplicates detected")
    baseline_path = ROOT / "artifacts/expansion-20261115/teacher_answers.csv"
    baseline_prompts = defaultdict(list)
    with baseline_path.open(encoding="utf-8-sig", newline="") as stream:
        baseline_rows = list(csv.DictReader(stream))
    for row in baseline_rows:
        baseline_prompts[normalized(row["問題"])].append(row["ID"])
    baseline_exact = [{"id": q["id"], "existing_ids": baseline_prompts[normalized(q["prompt"])]}
                      for q in questions if normalized(q["prompt"]) in baseline_prompts]
    require(not baseline_exact, "New prompt exactly duplicates baseline prompt")
    grams = {q["id"]: ngrams(q["prompt"]) for q in questions}
    near_duplicates = []
    for a, b in itertools.combinations(questions, 2):
        if a["subject"] != b["subject"]:
            continue
        ga, gb = grams[a["id"]], grams[b["id"]]
        score = len(ga & gb) / len(ga | gb) if ga | gb else 1
        if score >= .72:
            near_duplicates.append({"a": a["id"], "b": b["id"], "jaccard_3gram": round(score, 5),
                "same_family": a["family_id"] == b["family_id"],
                "declared_numeric_drill": a["family_kind"] == b["family_kind"] == "numeric_drill" and a["family_id"] == b["family_id"]})
    write_json(output / "near_duplicates.json", {"threshold": .72, "pairs": near_duplicates,
        "normalized_prompt_duplicates": exact_duplicates, "number_masked_groups": structural_duplicates,
        "limitation": "Literal/structural candidates only; cannot prove zero semantic duplication"})
    # Literal answer/value collisions are candidates, not an automated leakage verdict.
    answers = defaultdict(list)
    for q in questions:
        text = normalized(q["correct_answer"])
        if len(text) >= 3:
            answers[text].append(q["id"])
        for token in re.findall(r"(?<![\d.])\d{2,4}(?![\d.])", q["correct_answer"]):
            answers[token].append(q["id"])
    leak_candidates = []
    for q in questions:
        text = normalized(q["explanation"])
        for answer, ids in answers.items():
            others = sorted({qid for qid in ids if qid != q["id"]})
            if others and answer in text:
                leak_candidates.append({"explanation_id": q["id"], "matched_text": answer,
                    "other_answer_ids": others, "match_type": "answer_text",
                    "status": "literal_candidate_requires_context_review"})
    numeric_answers = defaultdict(list)
    for q in questions:
        if q["oracle"]["kind"] != "none":
            numeric_answers[Fraction(str(q["oracle"]["expected"]))].append(q["id"])
    for q in questions:
        text = unicodedata.normalize("NFKC", q["explanation"]).replace("−", "-")
        for token in re.findall(r"(?<![\d.])[+-]?\d+(?:\.\d+)?(?:/\d+)?(?![\d.])", text):
            others = sorted({qid for qid in numeric_answers.get(Fraction(token), []) if qid != q["id"]})
            if others:
                leak_candidates.append({"explanation_id": q["id"], "matched_text": token,
                    "other_answer_ids": others, "match_type": "numeric_value_including_single_digits",
                    "status": "literal_candidate_requires_context_review"})
    write_json(output / "answer_leak_candidates.json", leak_candidates)
    old_candidates = []
    author_change_count = 0
    author_paths = sorted(args.author_changes_dir.glob("author_changes_*.json"))
    require({p.name for p in author_paths} == {f"author_changes_{s}.json" for s in SUBJECTS},
            "Expected exactly the five named subject change logs; old-definition scan unavailable")
    for path in author_paths:
        for change in json.loads(path.read_text(encoding="utf-8")):
            author_change_count += 1
            before = change.get("before")
            if isinstance(before, str) and len(before) >= 8 and before != change.get("after"):
                q = by_id.get(change["id"], {})
                if before in json.dumps(q, ensure_ascii=False):
                    old_candidates.append({"id": change["id"], "field": change["field"], "old_text": before})
    write_json(output / "old_definition_candidates.json", old_candidates)
    numeric = [validate_question(q) for q in questions if q["oracle"]["kind"] != "none"]
    oracle_errors = [r for r in numeric if not r["passed"]]
    require(len(numeric) == 120, "Expected independent numerical oracle for 120")
    require(not oracle_errors, f"{len(oracle_errors)} independent oracle failures")
    for kind, items in (("length_band", length_band_outliers), ("form", form_mismatches), ("answer_leak_literal", leak_candidates), ("old_definition", old_candidates)):
        if items:
            warnings.append({"kind": kind, "candidate_count": len(items), "scope": "Needs recorded producer contextual review; not Claude verdict"})
    result = {"machine_gate": "PASS" if not failures else "FAIL", "failures": failures, "heuristic_warnings": warnings,
        "scope": "Machine structure, exact arithmetic and recorded-check coverage only; no content approval or Claude verdict",
        "question_sha256": hashlib.sha256((args.data_dir / "questions.json").read_bytes()).hexdigest(),
        "counts": {"questions": len(questions), "unique_ids": len(by_id), "subjects": dict(subject_counts),
            "families": len(by_family), "grade_subject_cells": len(cells), "questions_per_cell": sorted(set(cells.values())),
            "unique_normalized_prompts": len(normalized_groups), "choice_errors": choice_duplicates,
            "answer_errors": answer_errors, "misconception_errors": misconception_errors,
            "selected_pending": sum(q["claude_audit_status"] == "selected_pending" for q in questions),
            "not_submitted": sum(q["claude_audit_status"] == "not_submitted" for q in questions),
            "unaudited": sum(q["status"] == "unaudited" for q in questions), "claude_reviewed": 0},
        "csv": {"questions": csv_metrics, "changes": change_csv_metrics, "full_field_equal": exact_json(csv_values, questions)},
        "positions": positional,
        "positions_full_corpus": {"counts": [sum(q["answer"] == i for q in questions) for i in range(3)],
                                  "periods_1_to_5": all_position_periods},
        "period_definition": "A contiguous block of length 1..5 repeated at least three times; checked per subject and per pack",
        "qualifiers": dict(qualifier_counts),
        "lengths": {"correct_tied_or_unique_longest": len(correct_longest),
            "correct_tied_or_unique_longest_rate": len(correct_longest)/len(questions),
            "correct_unique_longest": len(correct_unique_longest), "correct_unique_longest_rate": len(correct_unique_longest)/len(questions),
            "band_outliers": length_band_outliers, "correct_unique_longest_ids": correct_unique_longest},
        "form": {"consistent_heuristic": len(questions)-len(form_mismatches), "mismatch_candidates": form_mismatches,
            "limitation": "Coarse surface-form check; syntax and meaning require reading"},
        "leak_scan": {"literal_candidates": len(leak_candidates),
            "numeric_value_candidates": sum(r["match_type"] == "numeric_value_including_single_digits" for r in leak_candidates),
            "old_definition_candidates": len(old_candidates),
            "limitation": "Common values/words cause false positives; no inference of leakage-free content"},
        "change_table": {"rows": len(changes), "expected_rows": len(expected_changes),
            "missing_rows": len(set(expected_changes)-set(change_keys)), "extra_rows": len(set(change_keys)-set(expected_changes)),
            "before_mismatches": change_before_errors, "after_mismatches": change_after_errors,
            "author_intermediate_edits": author_change_count, "comparison": "All C1 question fields are additions against the empty C1 namespace at base"},
        "duplicates": {"normalized_exact_groups": len(exact_duplicates), "near_pairs_3gram_072": len(near_duplicates),
            "near_pairs_cross_family": sum(not r["same_family"] for r in near_duplicates),
            "near_pairs_declared_numeric_drill": sum(r["declared_numeric_drill"] for r in near_duplicates),
            "number_masked_structure_groups": len(structural_duplicates),
            "number_masked_question_count": sum(len(x) for x in structural_duplicates),
            "baseline_question_rows": len(baseline_rows), "baseline_exact_matches": baseline_exact,
            "baseline_scope": "Only normalized exact prompts checked against prior teacher CSV; no full historical semantic audit"},
        "oracle": {"checked": len(numeric), "passed": len(numeric)-len(oracle_errors), "failed": len(oracle_errors), "results": numeric},
        "self_audit": {"recorded": len(questions)-len(self_audit_incomplete), "incomplete_ids": self_audit_incomplete,
            "hidden_answer_solved": len(questions)-len(blind_missing), "hidden_answer_mismatch_ids": blind_mismatch,
            "hidden_answer_objections": blind_objections,
            "counterexample_found_count": len(counterexamples), "counterexample_found_ids": counterexamples,
            "fixed_count": len(fixed), "fixed_ids": fixed, "remaining_concerns": remaining,
            "classification": "ChatGPT producer self-check only; independent Claude audit = 0"},
        "sources": {"references_by_state": dict(source_states), "unique_urls_by_state": {key: sorted(value) for key, value in source_urls.items()},
            "scope": "Source assertions are author records; availability, body retrieval and answer cross-check remain distinct"}}
    write_json(output / "machine_results.json", result)
    print(json.dumps({"output_dir": str(output), "machine_gate": result["machine_gate"], "counts": result["counts"],
        "csv": result["csv"], "duplicate_metrics": result["duplicates"], "oracle_checked": len(numeric),
        "oracle_failed": len(oracle_errors), "self_audit_recorded": result["self_audit"]["recorded"],
        "blind_mismatches": blind_mismatch, "heuristic_warnings": warnings, "failures": failures}, ensure_ascii=False))
    return bool(failures)

if __name__ == "__main__":
    raise SystemExit(main())
