#!/usr/bin/env python3
"""Independent exact-arithmetic oracle for cycle 1 numerical questions.

This module never evaluates a question's ``formula`` or trusts its registered
answer while solving.  A numerical pass is not a content-audit verdict.
CLI reports go to a fresh temporary directory unless --output-dir is supplied.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import json
from math import isqrt
from pathlib import Path
import re
import tempfile
import unicodedata


def as_fraction(value):
    """Read a finite JSON number, decimal string or rational string exactly."""
    if isinstance(value, bool) or value is None:
        raise ValueError(f"Not a numerical value: {value!r}")
    if not isinstance(value, (int, float, str, Fraction)):
        raise ValueError(f"Unsupported number type: {type(value).__name__}")
    if isinstance(value, Fraction):
        return value
    text = str(value).strip()
    if not re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:/[+-]?(?:\d+(?:\.\d*)?|\.\d+))?", text):
        raise ValueError(f"Not a finite decimal or rational: {value!r}")
    if "/" in text:
        numerator, denominator = text.split("/", 1)
        return Fraction(numerator) / Fraction(denominator)
    return Fraction(text)


def canonical(value):
    number = as_fraction(value)
    return number.numerator if number.denominator == 1 else f"{number.numerator}/{number.denominator}"


def _integer(value, name):
    number = as_fraction(value)
    if number.denominator != 1:
        raise ValueError(f"{name} must be an integer")
    return number.numerator


def _positive(value, name):
    number = as_fraction(value)
    if number <= 0:
        raise ValueError(f"{name} must be positive")
    return number


def _linear_system(rows, rhs):
    """Reduced row elimination; used rather than authors' closed formulas."""
    size = len(rhs)
    matrix = [[as_fraction(x) for x in row] + [as_fraction(y)] for row, y in zip(rows, rhs)]
    if len(matrix) != size or any(len(row) != size + 1 for row in matrix):
        raise ValueError("A square linear system is required")
    for col in range(size):
        pivot = next((r for r in range(col, size) if matrix[r][col]), None)
        if pivot is None:
            raise ValueError("Linear system has no unique solution")
        matrix[col], matrix[pivot] = matrix[pivot], matrix[col]
        divisor = matrix[col][col]
        matrix[col] = [value / divisor for value in matrix[col]]
        for row in range(size):
            if row != col:
                scale = matrix[row][col]
                matrix[row] = [value - scale * basis for value, basis in zip(matrix[row], matrix[col])]
    return [row[-1] for row in matrix]


def _median(values):
    values = sorted(as_fraction(value) for value in values)
    count = len(values)
    if count == 0:
        raise ValueError("Cannot take median of empty data")
    if count % 2:
        return values[count // 2]
    return sum(values[count // 2 - 1 : count // 2 + 1], Fraction()) / 2


def _factorization(number):
    if number <= 0:
        raise ValueError("Prime factorization requires a positive integer")
    factors = {}
    divisor = 2
    while divisor * divisor <= number:
        while number % divisor == 0:
            factors[divisor] = factors.get(divisor, 0) + 1
            number //= divisor
        divisor += 1
    if number > 1:
        factors[number] = factors.get(number, 0) + 1
    return factors


def solve(question):
    """Return {value, method} using only kind/inputs; unknown kinds fail closed."""
    oracle = question.get("oracle", {})
    kind = oracle.get("kind")
    data = oracle.get("inputs")
    if not isinstance(data, dict):
        raise ValueError("oracle.inputs must be an object")
    n = lambda key: as_fraction(data[key])
    p = lambda key: _positive(data[key], key)
    i = lambda key: _integer(data[key], key)

    if kind == "signed_sum":
        a, b = i("a"), i("b")
        # Cancel positive and negative counters, independently of formula text.
        positive = sum(abs(x) for x in (a, b) if x >= 0)
        negative = sum(abs(x) for x in (a, b) if x < 0)
        result = positive - negative
        method = "Count positive/negative unit counters, cancel opposite pairs."
    elif kind == "linear_equation":
        a, b, c = n("a"), n("b"), n("c")
        result = _linear_system([[a]], [c - b])[0]
        if a * result + b != c:
            raise ArithmeticError("Equation substitution failed")
        method = "Exact row elimination on the one-variable equation, then substitution."
    elif kind == "inverse_proportion":
        x1, y1, x2 = p("x1"), p("y1"), p("x2")
        constant, result = _linear_system([[1, 0], [1, -x2]], [x1 * y1, 0])
        if x1 * y1 != x2 * result or constant != x1 * y1:
            raise ArithmeticError("Inverse-proportion invariant failed")
        method = "Solve for common xy product and missing y as a two-variable linear system."
    elif kind == "triangular_prism_volume":
        base, height, length = p("base"), p("height"), p("length")
        vertices = [(Fraction(), Fraction()), (base, Fraction()), (Fraction(), height)]
        cross_sum = sum(x1 * y2 - y1 * x2 for (x1, y1), (x2, y2) in zip(vertices, vertices[1:] + vertices[:1]))
        result = abs(cross_sum) / 2 * length
        method = "Shoelace area of triangle coordinates, then extrude through prism length."
    elif kind == "simultaneous_x":
        a, b, c, d, e, f = (n(key) for key in ("a", "b", "c", "d", "e", "f"))
        result, y = _linear_system([[a, b], [c, d]], [e, f])
        if a * result + b * y != e or c * result + d * y != f:
            raise ArithmeticError("Simultaneous-equation substitution failed")
        method = "Fraction Gaussian row reduction and substitution into both equations."
    elif kind == "affine_rate":
        x1, y1, x2, y2 = (n(key) for key in ("x1", "y1", "x2", "y2"))
        result, intercept = _linear_system([[x1, 1], [x2, 1]], [y1, y2])
        if result * x1 + intercept != y1 or result * x2 + intercept != y2:
            raise ArithmeticError("Affine endpoint check failed")
        method = "Fit slope and intercept to both points by Fraction row reduction."
    elif kind == "two_dice_sum":
        target = i("target")
        outcomes = [(first, second) for first in range(1, 7) for second in range(1, 7)]
        result = Fraction(sum(first + second == target for first, second in outcomes), len(outcomes))
        method = "Enumerate all 36 ordered equally likely dice outcomes."
    elif kind == "interquartile_range":
        values = sorted(as_fraction(value) for value in data["data"])
        if len(values) != 8:
            raise ValueError("Contract requires exactly eight observations")
        result = _median(values[4:]) - _median(values[:4])
        method = "Sort observations anew and find medians of the lower and upper four."
    elif kind == "radical_coefficient":
        number = i("n")
        factors = _factorization(number)
        result, remainder = 1, 1
        for prime, power in factors.items():
            result *= prime ** (power // 2)
            remainder *= prime ** (power % 2)
        if result * result * remainder != number:
            raise ArithmeticError("Radical reconstruction failed")
        method = "Prime-factorize n, pair equal prime factors and reconstruct n=k²m."
    elif kind == "quadratic_larger_root":
        root_sum, product = i("sum"), i("product")
        if product == 0:
            roots = {0, root_sum}
        else:
            divisors = {divisor for divisor in range(1, isqrt(abs(product)) + 1) if product % divisor == 0}
            candidates = set()
            for divisor in divisors:
                candidates.update((divisor, -divisor, abs(product) // divisor, -abs(product) // divisor))
            roots = {root for root in candidates if root * root - root_sum * root + product == 0}
        if not roots or any(root_sum - root not in roots for root in roots):
            raise ValueError("Contract requires integer roots; integer factor search failed")
        result = max(roots)
        method = "Enumerate signed integer divisors, substitute each into the polynomial, select larger root."
    elif kind == "quadratic_average_rate":
        a, x1, x2 = n("a"), n("x1"), n("x2")
        if x1 == x2:
            raise ValueError("Average-rate interval must have distinct endpoints")
        y1, y2 = a * x1**2, a * x2**2
        result, intercept = _linear_system([[x1, 1], [x2, 1]], [y1, y2])
        method = "Calculate two endpoint heights and fit their secant line by row reduction."
    elif kind == "pythagorean_leg_square":
        hypotenuse, leg = p("hypotenuse"), p("leg")
        if hypotenuse <= leg:
            raise ValueError("Hypotenuse must exceed the known leg")
        result = (hypotenuse - leg) * (hypotenuse + leg)
        method = "Use factored difference of squares (c−a)(c+a), independently of author square subtraction."
    elif kind == "sci_density":
        mass, volume = p("mass_g"), p("volume_cm3")
        result = _linear_system([[volume]], [mass])[0]
        method = "Solve density × volume = total mass with exact row elimination."
    elif kind == "sci_mass_percent":
        solute, solvent = p("solute_g"), p("solvent_g")
        result = _linear_system([[solute + solvent]], [100 * solute])[0]
        method = "Solve a 100 g-equivalent mixture balance including both solvent and solute."
    elif kind == "sci_recrystallization":
        hot, cool, water = p("hot_solubility"), p("cool_solubility"), p("water_g")
        if hot < cool:
            raise ValueError("Hot solubility must not be below cool solubility")
        dissolved_hot = _linear_system([[100]], [hot * water])[0]
        dissolved_cool = _linear_system([[100]], [cool * water])[0]
        result = dissolved_hot - dissolved_cool
        method = "Independently scale hot/cool dissolved masses to fixed water mass and subtract balances."
    elif kind == "sci_spring_extension":
        force, extension, target = p("reference_force_N"), p("reference_extension_cm"), p("target_force_N")
        stiffness = _linear_system([[extension]], [force])[0]
        result = _linear_system([[stiffness]], [target])[0]
        method = "Infer force per extension, then solve target force = stiffness × target extension."
    elif kind == "sci_ohm_current":
        voltage, resistance = p("voltage_V"), p("resistance_ohm")
        result = _linear_system([[resistance]], [voltage])[0]
        method = "Solve the circuit constraint R × I = V with Fraction elimination."
    elif kind == "sci_electric_energy":
        voltage, current, duration = p("voltage_V"), p("current_A"), p("time_s")
        charge = current * duration
        result = voltage * charge
        method = "Find transferred charge I×t, then use energy per unit charge V."
    elif kind == "sci_reaction_product":
        metal, metal_ratio, oxygen_ratio = p("metal_mass_g"), p("metal_ratio"), p("oxygen_ratio")
        oxygen = _linear_system([[metal_ratio]], [metal * oxygen_ratio])[0]
        result = metal + oxygen
        method = "Find oxygen mass by ratio balance, then conserve metal-plus-oxygen mass."
    elif kind == "sci_relative_humidity":
        actual, saturation = n("actual_g_per_m3"), p("saturation_g_per_m3")
        if not 0 <= actual <= saturation:
            raise ValueError("Actual water vapor must be between zero and saturation")
        deficit_percent = _linear_system([[saturation]], [100 * (saturation - actual)])[0]
        result = 100 - deficit_percent
        method = "Calculate the unsaturated percentage and subtract it from 100 percent."
    elif kind == "sci_two_interval_speed":
        distance1, time1, distance2, time2 = (p(key) for key in ("first_distance_m", "first_time_s", "second_distance_m", "second_time_s"))
        result = _linear_system([[time1 + time2]], [distance1 + distance2])[0]
        method = "Solve v × total elapsed time = total travelled distance."
    elif kind == "sci_work_power":
        force, distance, duration = p("force_N"), p("distance_m"), p("time_s")
        speed = _linear_system([[duration]], [distance])[0]
        result = force * speed
        method = "Calculate displacement per second, then power = force × that speed."
    elif kind == "sci_potential_to_kinetic":
        mass, height, gravity = p("mass_kg"), p("height_m"), p("gravity_N_per_kg")
        weight = mass * gravity
        # Conservation: final kinetic energy equals gravitational work.
        result = sum((weight * height,), Fraction())
        method = "Compute gravitational force from mass and field strength, then gravitational work over the descent."
    elif kind == "sci_neutralization_volume":
        acid, base, target = p("reference_acid_mL"), p("reference_base_mL"), p("target_acid_mL")
        # Choose one arbitrary common amount-unit per reference acid volume.
        acid_amount_per_ml = 1 / acid
        base_amount_per_ml = 1 / base
        result = _linear_system([[base_amount_per_ml]], [target * acid_amount_per_ml])[0]
        method = "Assign common neutralizing amount to reference samples, balance amount for the new acid volume."
    else:
        raise ValueError(f"Unsupported oracle kind: {kind!r}")
    return {"value": canonical(result), "method": method}


UNIT_BY_KIND = {
    "triangular_prism_volume": "cm3", "pythagorean_leg_square": "cm2",
    "sci_density": "g/cm3", "sci_mass_percent": "%", "sci_recrystallization": "g",
    "sci_spring_extension": "cm", "sci_ohm_current": "A", "sci_electric_energy": "J",
    "sci_reaction_product": "g", "sci_relative_humidity": "%", "sci_two_interval_speed": "m/s",
    "sci_work_power": "W", "sci_potential_to_kinetic": "J", "sci_neutralization_volume": "mL",
}


def _parse_display(text):
    normalized = unicodedata.normalize("NFKC", str(text)).replace("−", "-").replace("–", "-")
    normalized = re.sub(r"\s+", "", normalized)
    match = re.fullmatch(r"(?:[xy]=)?([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:/[+-]?(?:\d+(?:\.\d*)?|\.\d+))?)(.*)", normalized)
    if match is None:
        raise ValueError(f"Cannot parse single numeric choice: {text!r}")
    value, unit = match.groups()
    if unit not in set(UNIT_BY_KIND.values()) | {""}:
        raise ValueError(f"Unrecognized or ambiguous numeric-choice unit: {unit!r}")
    return as_fraction(value), unit


def display_value(text):
    """Canonical mathematical value of an unambiguous number-with-unit choice."""
    return canonical(_parse_display(text)[0])


def check_display(question, value):
    """Check registered option text, answer index, numeric uniqueness, and units."""
    errors = []
    choices = question.get("choices", [])
    answer = question.get("answer")
    if len(choices) != 3 or isinstance(answer, bool) or not isinstance(answer, int) or not 0 <= answer < 3:
        return {"passed": False, "errors": ["Exactly three choices and an answer index 0..2 are required"]}
    if question.get("correct_answer") != choices[answer]:
        errors.append("correct_answer does not equal choices[answer]")
    parsed = []
    expected_unit = UNIT_BY_KIND.get(question.get("oracle", {}).get("kind"), "")
    for index, choice in enumerate(choices):
        try:
            numeric_value, unit = _parse_display(choice)
            parsed.append((index, numeric_value, unit))
            if unit != expected_unit:
                errors.append(f"Choice {index} unit {unit!r} differs from expected {expected_unit!r}")
        except (ValueError, ZeroDivisionError) as exc:
            errors.append(f"Choice {index}: {exc}")
    if len(parsed) == 3:
        if len({item[1] for item in parsed}) != 3:
            errors.append("Choices contain equal mathematical values")
        if parsed[answer][1] != as_fraction(value):
            errors.append("Displayed registered answer does not equal independent oracle result")
        if sum(item[1] == as_fraction(value) for item in parsed) != 1:
            errors.append("Independent result does not match exactly one displayed choice")
    return {
        "passed": not errors, "errors": errors,
        "correct_display_value": canonical(parsed[answer][1]) if len(parsed) == 3 else None,
        "expected_unit": expected_unit,
    }


def misconception_values(question):
    """Recompute tagged error-model values; never read the displayed values."""
    data = question["oracle"]["inputs"]
    parameters = question.get("parameters", {})
    kind = question["oracle"]["kind"]
    n = lambda key: as_fraction(data[key])
    aux = lambda key: as_fraction(parameters[key])
    ratio = lambda numerator, denominator: _linear_system([[denominator]], [numerator])[0]
    values = {}
    if kind == "signed_sum":
        values = {"add_absolute_values": abs(n("a")) + abs(n("b")), "sign_of_smaller_magnitude": -as_fraction(solve(question)["value"])}
    elif kind == "linear_equation":
        values = {"same_sign_transposition": ratio(n("c") + n("b"), n("a")), "omit_dividing_coefficient": n("c") - n("b")}
    elif kind == "inverse_proportion":
        values = {"use_direct_proportion": ratio(n("y1") * n("x2"), n("x1")), "assume_constant_sum": n("x1") + n("y1") - n("x2")}
    elif kind == "triangular_prism_volume":
        rectangular = n("base") * n("height") * n("length")
        values = {"omit_triangle_half": rectangular, "stop_at_base_area": ratio(n("base") * n("height"), 2)}
    elif kind == "simultaneous_x":
        a, b, c, d, e, f = (n(key) for key in ("a", "b", "c", "d", "e", "f"))
        x, y = _linear_system([[a, b], [c, d]], [e, f])
        values = {"swap_x_and_y": y, "ignore_y_term": ratio(e, a)}
    elif kind == "affine_rate":
        dx, dy = n("x2") - n("x1"), n("y2") - n("y1")
        values = {"use_delta_y_only": dy, "invert_rate": ratio(dx, dy)}
    elif kind == "two_dice_sum":
        target = _integer(data["target"], "target")
        unordered = {(min(first, second), max(first, second)) for first in range(1, 7) for second in range(1, 7) if first + second == target}
        values = {"merge_dice_order": Fraction(len(unordered), 36), "equiprobable_sums": Fraction(1, 11)}
    elif kind == "interquartile_range":
        observations = sorted(as_fraction(value) for value in data["data"])
        values = {"use_full_range": observations[-1] - observations[0], "use_median": _median(observations)}
    elif kind == "radical_coefficient":
        coefficient = as_fraction(solve(question)["value"])
        square = coefficient * coefficient
        values = {"extract_square_without_root": square, "swap_coefficient_and_radicand": ratio(n("n"), square)}
    elif kind == "quadratic_larger_root":
        larger = as_fraction(solve(question)["value"])
        values = {"choose_smaller_root": n("sum") - larger, "use_sum_as_root": n("sum")}
    elif kind == "quadratic_average_rate":
        values = {"use_a_times_delta_x": n("a") * (n("x2") - n("x1")), "omit_dividing_delta_x": n("a") * (n("x2")**2 - n("x1")**2)}
    elif kind == "pythagorean_leg_square":
        values = {"add_squared_lengths_for_leg": n("hypotenuse")**2 + n("leg")**2, "square_difference_of_lengths": (n("hypotenuse") - n("leg"))**2}
    elif kind == "sci_density":
        values = {"final_reading_as_volume": ratio(n("mass_g"), aux("water_after_cm3")), "initial_reading_as_volume": ratio(n("mass_g"), aux("water_before_cm3"))}
    elif kind == "sci_mass_percent":
        solute, solvent = n("solute_g"), n("solvent_g")
        values = {"solvent_denominator": ratio(solute * 100, solvent), "percent_factor_omitted": ratio(solute, solute + solvent), "solvent_fraction": ratio(solvent * 100, solute + solvent)}
    elif kind == "sci_recrystallization":
        values = {"water_scale_omitted": n("hot_solubility") - n("cool_solubility"), "dissolved_remainder_as_crystals": ratio(n("cool_solubility") * n("water_g"), 100)}
    elif kind == "sci_spring_extension":
        correct = as_fraction(solve(question)["value"])
        values = {"total_length_as_extension": correct + aux("natural_length_cm"), "inverse_proportion": ratio(n("reference_extension_cm") * n("reference_force_N"), n("target_force_N"))}
    elif kind == "sci_ohm_current":
        values = {"ohm_multiply": n("voltage_V") * n("resistance_ohm"), "ohm_inverted": ratio(n("resistance_ohm"), n("voltage_V"))}
    elif kind == "sci_electric_energy":
        values = {"current_factor_omitted": n("voltage_V") * n("time_s"), "power_as_energy": n("voltage_V") * n("current_A")}
    elif kind == "sci_reaction_product":
        metal, metal_ratio, oxygen_ratio = n("metal_mass_g"), n("metal_ratio"), n("oxygen_ratio")
        oxygen = ratio(metal * oxygen_ratio, metal_ratio)
        values = {"oxygen_only": oxygen, "ratio_reversed_total": metal + ratio(metal * metal_ratio, oxygen_ratio), "oxygen_subtracted": metal - oxygen}
    elif kind == "sci_relative_humidity":
        actual, saturation = n("actual_g_per_m3"), n("saturation_g_per_m3")
        values = {"vapor_deficit_as_humidity": ratio(100 * (saturation - actual), saturation), "percent_factor_omitted": ratio(actual, saturation)}
    elif kind == "sci_two_interval_speed":
        d1, t1, d2, t2 = (n(key) for key in ("first_distance_m", "first_time_s", "second_distance_m", "second_time_s"))
        values = {"unweighted_mean_of_speeds": (ratio(d1, t1) + ratio(d2, t2)) / 2, "second_interval_time_omitted": ratio(d1 + d2, t1)}
    elif kind == "sci_work_power":
        values = {"work_as_power": n("force_N") * n("distance_m"), "speed_inverted": ratio(n("force_N") * n("time_s"), n("distance_m"))}
    elif kind == "sci_potential_to_kinetic":
        values = {"mass_as_weight": n("mass_kg") * n("height_m"), "height_divisor": ratio(n("mass_kg") * n("gravity_N_per_kg"), n("height_m"))}
    elif kind == "sci_neutralization_volume":
        values = {"reference_volume_unchanged": n("reference_base_mL"), "inverse_volume_proportion": ratio(n("reference_base_mL") * n("reference_acid_mL"), n("target_acid_mL"))}
    return {tag: canonical(value) for tag, value in values.items()}


def check_misconceptions(question):
    errors, results = [], []
    models = misconception_values(question)
    if not models:
        return {"implemented": False, "checked": 0, "errors": [], "results": [], "scope": "No error-model contract implemented for this kind yet"}
    misconceptions = question.get("misconceptions", [])
    answer = question.get("answer")
    expected_indices = set(range(3)) - {answer}
    actual_indices = [item.get("choice_index") for item in misconceptions]
    if len(misconceptions) != 2 or len(set(actual_indices)) != 2 or set(actual_indices) != expected_indices:
        errors.append("Misconceptions must cover each of the two wrong choices exactly once")
    if len({item.get("tag") for item in misconceptions}) != 2:
        errors.append("The two misconceptions must have distinct tags")
    for item in misconceptions:
        index, tag = item.get("choice_index"), item.get("tag")
        result = {"choice_index": index, "tag": tag, "passed": False}
        if tag not in models:
            errors.append(f"Unsupported misconception tag {tag!r} for {question['oracle']['kind']}")
        elif isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < 3:
            errors.append(f"Invalid misconception choice_index {index!r}")
        else:
            expected = models[tag]
            actual = display_value(question["choices"][index])
            result.update({"computed_value": expected, "display_value": actual, "passed": as_fraction(expected) == as_fraction(actual)})
            if not result["passed"]:
                errors.append(f"Misconception {tag!r} computes {expected!r}, but choice {index} displays {actual!r}")
        results.append(result)
    return {"implemented": True, "checked": len(results), "errors": errors, "results": results}


def validate_question(question):
    record = {"id": question.get("id"), "kind": question.get("oracle", {}).get("kind"), "passed": False, "errors": []}
    try:
        solved = solve(question)
        record.update(solved)
        expected = question.get("oracle", {}).get("expected")
        record["registered_expected"] = expected
        if as_fraction(solved["value"]) != as_fraction(expected):
            record["errors"].append("Independent result differs from oracle.expected")
        display = check_display(question, solved["value"])
        record["display"] = display
        record["errors"].extend(display["errors"])
        # Error-model checking is separate from finding the correct answer.
        # Contract availability is reported rather than silently implied.
        if question.get("misconceptions") is not None:
            misconception_check = check_misconceptions(question)
            record["misconceptions"] = misconception_check
            record["errors"].extend(misconception_check["errors"])
    except (ValueError, KeyError, TypeError, IndexError, ArithmeticError) as exc:
        record["errors"].append(f"{type(exc).__name__}: {exc}")
    record["passed"] = not record["errors"]
    return record


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("questions", nargs="+", type=Path)
    parser.add_argument("--output-dir", type=Path, default=None)
    args = parser.parse_args(argv)
    output_dir = args.output_dir or Path(tempfile.mkdtemp(prefix="manabi-cycle1-oracle-"))
    output_dir.mkdir(parents=True, exist_ok=True)
    results, skipped, input_sha256 = [], [], {}
    for path in args.questions:
        raw = path.read_bytes()
        input_sha256[str(path)] = hashlib.sha256(raw).hexdigest()
        document = json.loads(raw.decode("utf-8"))
        questions = document if isinstance(document, list) else document["questions"]
        for question in questions:
            if question.get("semantic_class") == "numeric" or question.get("oracle", {}).get("kind") not in (None, "none"):
                results.append(validate_question(question))
            else:
                skipped.append(question.get("id"))
    summary = {
        "scope": "Independent mathematical recomputation and display consistency only; not content approval.",
        "inputs": [str(path) for path in args.questions],
        "input_sha256": input_sha256,
        "checked": len(results), "passed": sum(item["passed"] for item in results),
        "failed": sum(not item["passed"] for item in results), "skipped_non_numeric": len(skipped),
        "error_model_choices_checked": sum(item.get("misconceptions", {}).get("checked", 0) for item in results),
        "error_model_choices_failed": sum(sum(not model["passed"] for model in item.get("misconceptions", {}).get("results", [])) for item in results),
        "error_model_unimplemented_questions": sum(item.get("misconceptions", {}).get("implemented") is False for item in results),
        "unsupported_kinds_fail": True, "arithmetic": "fractions.Fraction (exact)",
        "results": results, "skipped_ids": skipped,
    }
    report_path = output_dir / "oracle_results.json"
    # Exclusive creation also protects a tracked report if --output-dir points
    # at a repository directory.  Callers must select a new output location.
    with report_path.open("x", encoding="utf-8") as report:
        report.write(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({key: value for key, value in summary.items() if key not in ("results", "skipped_ids")}, ensure_ascii=False))
    print(f"Report: {report_path}")
    return 1 if summary["failed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
