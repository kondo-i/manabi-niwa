"""Arithmetic and negative-case checks for the independent oracle implementation."""

import copy
import unittest

from oracle import as_fraction, check_display, display_value, solve, validate_question


class OracleTests(unittest.TestCase):
    def test_each_supported_kind(self):
        cases = [
            ("signed_sum", {"a": -9, "b": 14}, 5),
            ("linear_equation", {"a": 3, "b": 4, "c": 19}, 5),
            ("inverse_proportion", {"x1": 3, "y1": 8, "x2": 4}, 6),
            ("triangular_prism_volume", {"base": 3, "height": 4, "length": 5}, 30),
            ("simultaneous_x", {"a": 2, "b": 1, "c": 1, "d": -1, "e": 8, "f": 1}, 3),
            ("affine_rate", {"x1": 2, "y1": 7, "x2": 4, "y2": 13}, 3),
            ("two_dice_sum", {"target": 7}, "1/6"),
            ("interquartile_range", {"data": [8, 7, 6, 5, 4, 3, 2, 1]}, 4),
            ("radical_coefficient", {"n": 72}, 6),
            ("quadratic_larger_root", {"sum": 1, "product": -6}, 3),
            ("quadratic_average_rate", {"a": 2, "x1": -1, "x2": 3}, 4),
            ("pythagorean_leg_square", {"hypotenuse": 13, "leg": 5}, 144),
            ("sci_density", {"mass_g": 27, "volume_cm3": 10}, "27/10"),
            ("sci_mass_percent", {"solute_g": 8, "solvent_g": 72}, 10),
            ("sci_recrystallization", {"hot_solubility": 60, "cool_solubility": 20, "water_g": 50}, 20),
            ("sci_spring_extension", {"reference_force_N": 2, "reference_extension_cm": 3, "target_force_N": 5}, "15/2"),
            ("sci_ohm_current", {"voltage_V": 6, "resistance_ohm": 4}, "3/2"),
            ("sci_electric_energy", {"voltage_V": 6, "current_A": "0.5", "time_s": 20}, 60),
            ("sci_reaction_product", {"metal_mass_g": 3, "metal_ratio": 3, "oxygen_ratio": 2}, 5),
            ("sci_relative_humidity", {"actual_g_per_m3": 12, "saturation_g_per_m3": 20}, 60),
            ("sci_two_interval_speed", {"first_distance_m": 30, "first_time_s": 10, "second_distance_m": 50, "second_time_s": 10}, 4),
            ("sci_work_power", {"force_N": 10, "distance_m": 5, "time_s": 2}, 25),
            ("sci_potential_to_kinetic", {"mass_kg": 2, "height_m": 3, "gravity_N_per_kg": 10}, 60),
            ("sci_neutralization_volume", {"reference_acid_mL": 10, "reference_base_mL": 15, "target_acid_mL": 20}, 30),
        ]
        for kind, inputs, expected in cases:
            with self.subTest(kind=kind):
                self.assertEqual(as_fraction(solve({"oracle": {"kind": kind, "inputs": inputs}})["value"]), as_fraction(expected))

    def test_display_cases(self):
        for text, expected in [("x = -3", -3), ("2.7 g/cm³", "27/10"), ("5/36", "5/36"), ("144 cm²", 144), ("60 %", 60), ("2.5 m/s", "5/2")]:
            with self.subTest(text=text):
                self.assertEqual(as_fraction(display_value(text)), as_fraction(expected))

    def test_invalid_or_nonunique_inputs_fail(self):
        cases = [
            ("unsupported", {}),
            ("linear_equation", {"a": 0, "b": 1, "c": 2}),
            ("simultaneous_x", {"a": 1, "b": 2, "c": 2, "d": 4, "e": 3, "f": 6}),
            ("quadratic_larger_root", {"sum": 0, "product": -2}),
            ("interquartile_range", {"data": [1, 2, 3, 4]}),
            ("sci_relative_humidity", {"actual_g_per_m3": 21, "saturation_g_per_m3": 20}),
            ("sci_ohm_current", {"voltage_V": 10, "resistance_ohm": 0}),
        ]
        for kind, inputs in cases:
            with self.subTest(kind=kind):
                with self.assertRaises((ValueError, ZeroDivisionError)):
                    solve({"oracle": {"kind": kind, "inputs": inputs}})

    def test_repeated_and_zero_quadratic_roots(self):
        for inputs, expected in [({"sum": 6, "product": 9}, 3), ({"sum": -5, "product": 0}, 0), ({"sum": -5, "product": 6}, -2)]:
            with self.subTest(inputs=inputs):
                self.assertEqual(solve({"oracle": {"kind": "quadratic_larger_root", "inputs": inputs}})["value"], expected)

    def test_metadata_agreement_does_not_hide_wrong_display(self):
        question = {
            "id": "fixture", "oracle": {"kind": "sci_density", "inputs": {"mass_g": 27, "volume_cm3": 10}, "expected": "2.7"},
            "choices": ["2.7 g/cm³", "3.7 g/cm³", "1.7 g/cm³"], "answer": 0, "correct_answer": "2.7 g/cm³",
        }
        self.assertTrue(validate_question(question)["passed"])
        for changes in [
            {"choices": ["3.7 g/cm³", "2.7 g/cm³", "1.7 g/cm³"], "correct_answer": "3.7 g/cm³"},
            {"choices": ["2.7 g/cm³", "27/10 g/cm³", "1.7 g/cm³"]},
            {"choices": ["2.7 g", "3.7 g", "1.7 g"], "correct_answer": "2.7 g"},
        ]:
            corrupted = copy.deepcopy(question)
            corrupted.update(changes)
            with self.subTest(changes=changes):
                self.assertFalse(validate_question(corrupted)["passed"])

    def test_formula_and_registered_answer_are_not_solver_inputs(self):
        question = {"oracle": {"kind": "signed_sum", "inputs": {"a": -7, "b": 2}, "expected": 1000}, "formula": "invalid_or_malicious()", "correct_answer": "1000"}
        self.assertEqual(solve(question)["value"], -5)

    def test_misconception_value_and_tag_are_checked(self):
        question = {
            "id": "density-error-model", "oracle": {"kind": "sci_density", "inputs": {"mass_g": 24, "volume_cm3": 8}, "expected": 3},
            "parameters": {"water_before_cm3": 12, "water_after_cm3": 20},
            "choices": ["3 g/cm³", "1.2 g/cm³", "2 g/cm³"], "answer": 0, "correct_answer": "3 g/cm³",
            "misconceptions": [{"choice_index": 1, "tag": "final_reading_as_volume"}, {"choice_index": 2, "tag": "initial_reading_as_volume"}],
        }
        self.assertTrue(validate_question(question)["passed"])
        wrong_value = copy.deepcopy(question)
        wrong_value["choices"][1] = "1.3 g/cm³"
        self.assertFalse(validate_question(wrong_value)["passed"])
        wrong_tag = copy.deepcopy(question)
        wrong_tag["misconceptions"][1]["tag"] = "unknown_error"
        self.assertFalse(validate_question(wrong_tag)["passed"])

    def test_solvent_fraction_error_model(self):
        question = {
            "id": "mass-percent-solvent-fraction", "oracle": {"kind": "sci_mass_percent", "inputs": {"solute_g": 20, "solvent_g": 80}, "expected": 20},
            "choices": ["20 %", "25 %", "80 %"], "answer": 0, "correct_answer": "20 %",
            "misconceptions": [{"choice_index": 1, "tag": "solvent_denominator"}, {"choice_index": 2, "tag": "solvent_fraction"}],
        }
        result = validate_question(question)
        self.assertTrue(result["passed"], result["errors"])
        self.assertEqual(result["misconceptions"]["results"][1]["computed_value"], 80)


if __name__ == "__main__":
    unittest.main()
