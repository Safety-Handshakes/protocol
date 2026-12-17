"""Check relationships between the illustrative records that JSON Schema cannot validate."""

from collections import defaultdict
import json
from pathlib import Path
import unittest

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def read_examples():
    result = {}
    for file in EXAMPLES.glob("*/*.json"):
        record = json.loads(file.read_text())
        key = (record["id"], record["version"])
        if key in result:
            raise ValueError(f"Duplicate example version: {key}")
        result[key] = record
    return result


class ExampleTests(unittest.TestCase):
    def setUp(self):
        self.records = read_examples()

    def test_refinement_links_and_coverage(self):
        versions = defaultdict(list)
        for identifier, version in self.records:
            versions[identifier].append(version)
        for record in self.records.values():
            children = record.get("children", [])
            if not children:
                continue
            known = set(record["assumption"]["predicates"])
            parent = {"id": record["id"], "version": record["version"]}
            for child_id in children:
                (version,) = versions[child_id]
                child = self.records[child_id, version]
                self.assertEqual(child["parent"], parent)
                self.assertLessEqual(set(child["assumption"]["predicates"]), known)
                if child["claim"] == "enforced":
                    self.assertEqual(record["scope"]["phase"], child["scope"]["phase"])
                    known.update(child["guarantee"]["predicates"])
            for lemma in record["establishment"]["lemmas"]:
                self.assertLessEqual(set(lemma["from"]), known)
                known.add(lemma["to"])
            self.assertLessEqual(set(record["guarantee"]["predicates"]), known)

    def test_timing_and_claims(self):
        for record in self.records.values():
            with self.subTest(record=record["id"]):
                enforcers = record.get("enforcers", [])
                if record["claim"] != "enforced":
                    self.assertFalse(enforcers)
                elif not record.get("children"):
                    self.assertTrue(enforcers)
                timing = record.get("timing", {})
                if timing:
                    self.assertLessEqual(sum(timing["budget"].values()), timing["t_irr_s"])
                for evidence in record["assumption"].get("evidence", []):
                    reserve = timing.get("switch_s", 0) + timing.get("budget", {}).get("clock_s", 0)
                    self.assertGreater(evidence["max_age_s"], reserve)

    def test_numeric_floors(self):
        for record in self.records.values():
            for name, param in record["params"].items():
                with self.subTest(record=record["id"], parameter=name):
                    if param["tighter"] == "larger":
                        self.assertGreaterEqual(param["value"], param["floor"])
                    else:
                        self.assertLessEqual(param["value"], param["floor"])
                    if "range" in param:
                        lo, hi = param["range"]
                        self.assertLessEqual(lo, param["value"])
                        self.assertLessEqual(param["value"], hi)
