import unittest

from checker import check
from examples import EXAMPLES


class CheckerTests(unittest.TestCase):
    def test_examples(self):
        expected = {
            "Supported": ["SUPPORTED"],
            "Unsupported": ["UNSUPPORTED"],
            "Mixed": ["SUPPORTED", "UNSUPPORTED"],
        }
        self.assertEqual(EXAMPLES.keys(), expected.keys())
        if all(pair == ("", "") for pair in EXAMPLES.values()):
            self.skipTest("All three examples.py pairs are empty")
        for name, verdicts in expected.items():
            with self.subTest(example=name):
                reference, answer = EXAMPLES[name]
                self.assertTrue(reference.strip() and answer.strip(), "Incomplete example")
                results = check(reference, answer)
                self.assertEqual([r.verdict for r in results], verdicts)

    def test_mixed_claims(self):
        results = check("Customers may return unopened items.",
                        "Customers can return unopened items, but shipping is free.")
        self.assertEqual([r.verdict for r in results], ["SUPPORTED", "UNSUPPORTED"])
        self.assertEqual(results[0].evidence, "Customers may return unopened items.")

    def test_missing_conditions(self):
        for policy, answer, missing in [
            ("Only members qualify.", "Members qualify.", "Only"),
            ("Returns are free if you include the original purchase receipt.",
             "Returns are free.", "if you include the original purchase receipt"),
            ("Shipping is free unless expedited.", "Shipping is free.", "unless expedited"),
            ("We accept unopened items.", "We accept items.", "unopened"),
            ("Refunds take up to 5 days.", "Refunds take 5 days.", "up to"),
            ("Refunds take up to 5 days.", "Refunds take 8 days.", "up to"),
        ]:
            with self.subTest(policy=policy):
                result = check(policy, answer)[0]
                self.assertEqual(result.verdict, "UNSUPPORTED")
                self.assertIn(missing, result.reason)

    def test_direct_conflicts(self):
        policy = "Refunds take 5 days. Shipping is not free."
        results = check(policy, "Refunds take 10 days. Shipping is free.")
        self.assertEqual([r.verdict for r in results], ["CONTRADICTED"] * 2)

    def test_different_subject_or_unit(self):
        for answer in ["Exchanges take 8 days.", "Refunds take 8 hours.",
                       "Refunds do not take 8 days.", "Our shops sell shoes."]:
            with self.subTest(answer=answer):
                self.assertEqual(check("Refunds take 5 days.", answer)[0].verdict, "UNSUPPORTED")

    def test_exact_match_beats_nearby_number(self):
        result = check("Plans cost $5. Plans cost $8.", "Plans cost $8.")[0]
        self.assertEqual(result.verdict, "SUPPORTED")

    def test_compatible_limits_are_not_a_direct_conflict(self):
        result = check("Shipping takes up to 5 days.", "Shipping takes up to 3 days.")[0]
        self.assertEqual(result.verdict, "UNSUPPORTED")

    def test_empty_input(self):
        self.assertEqual(check("Shipping is free.", ""), [])
        self.assertEqual(check("", "Shipping is free.")[0].verdict, "UNSUPPORTED")
