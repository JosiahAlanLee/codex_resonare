import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ManifestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((ROOT / "codex.json").read_text(encoding="utf-8"))

    def test_part_ids_are_unique(self):
        ids = [part["id"] for part in self.manifest["parts"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_part_orders_are_contiguous(self):
        orders = sorted(part["order"] for part in self.manifest["parts"])
        self.assertEqual(orders, list(range(len(orders))))

    def test_every_part_has_a_question(self):
        for part in self.manifest["parts"]:
            with self.subTest(part=part["id"]):
                self.assertTrue(part["question"].strip())
                self.assertEqual(part["status"], "planned")

    def test_commissioned_relationship_is_preserved(self):
        self.assertTrue(self.manifest["standalone"])
        self.assertEqual(
            self.manifest["relationship_to_previous_codices"],
            "formal-dialogue",
        )

    def test_literature_and_attribution_policies_are_explicit(self):
        policies = self.manifest["policies"]
        self.assertTrue(policies["manuscript_first"])
        self.assertFalse(policies["real_people_as_fictional_speakers"])
        self.assertFalse(policies["thiel_as_single_thesis"])
        self.assertFalse(policies["hidden_authoritative_ending"])
        self.assertTrue(policies["append_only_objections"])
        self.assertFalse(
            policies["model_agreement_as_independent_corroboration"]
        )

    def test_proposal_documents_exist(self):
        for relative in (
            "docs/CONCEPT.md",
            "docs/ARCHITECTURE.md",
            "docs/SOURCES.md",
            "docs/DECISIONS.md",
            "docs/ANCHOR-COMPARISON.md",
            "docs/objections/register.md",
        ):
            with self.subTest(document=relative):
                self.assertTrue((ROOT / relative).is_file())

    def test_anchor_candidates_exist_and_selection_is_pending(self):
        self.assertEqual(self.manifest["narrative_anchor"], "Pending author selection")
        candidates = self.manifest["narrative_anchor_candidates"]
        self.assertEqual(len(candidates), 2)
        self.assertIn("not selected", self.manifest["anchor_recommendation"])
        for candidate in candidates:
            with self.subTest(candidate=candidate["title"]):
                self.assertTrue((ROOT / candidate["path"]).is_file())
                self.assertEqual(
                    candidate["status"], "complete-short-alternative-draft"
                )

    def test_manifest_source_ids_match_source_register(self):
        register = (ROOT / "docs/SOURCES.md").read_text(encoding="utf-8")
        registered = set(re.findall(r"^\| (S\d{2}[a-z]?) \|", register, re.MULTILINE))
        self.assertEqual(set(self.manifest["source_ids"]), registered)
        self.assertEqual(len(self.manifest["source_ids"]), len(registered))

    def test_objection_ids_are_unique_and_open(self):
        register = (ROOT / "docs/objections/register.md").read_text(
            encoding="utf-8"
        )
        ids = re.findall(r"^## (O-\d{3})$", register, flags=re.MULTILINE)
        statuses = re.findall(
            r"^\*\*Status:\*\* (\w+)$", register, flags=re.MULTILINE
        )
        self.assertGreaterEqual(len(ids), 1)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(statuses), len(ids))
        self.assertTrue(all(status == "open" for status in statuses))


if __name__ == "__main__":
    unittest.main()
