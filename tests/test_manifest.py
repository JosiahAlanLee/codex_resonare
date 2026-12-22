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
                self.assertIn(
                    part["status"],
                    {"planned", "provisional-draft-pending-review"},
                )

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

    def test_anchor_selection_and_candidates_are_recorded(self):
        self.assertEqual(self.manifest["narrative_anchor"], "The Bridge That Held")
        selection = self.manifest["anchor_selection"]
        self.assertEqual(selection["status"], "selected-by-author")
        self.assertEqual(
            selection["revision_status"], "provisional-draft-pending-review"
        )
        self.assertEqual(selection["publication_status"], "reviews-pending")
        self.assertTrue((ROOT / selection["revision_path"]).is_file())
        candidates = self.manifest["narrative_anchor_candidates"]
        self.assertEqual(len(candidates), 2)
        for candidate in candidates:
            with self.subTest(candidate=candidate["title"]):
                self.assertTrue((ROOT / candidate["path"]).is_file())
        by_title = {candidate["title"]: candidate for candidate in candidates}
        self.assertEqual(
            by_title["The Bridge That Held"]["status"],
            "selected-by-author-provisional-revision-pending-review",
        )
        self.assertEqual(
            by_title["The Bell That Worked"]["status"],
            "complete-short-alternative-draft-not-selected",
        )

    def test_manifest_source_ids_match_source_register(self):
        register = (ROOT / "docs/SOURCES.md").read_text(encoding="utf-8")
        registered = set(re.findall(r"^\| (S\d{2}[a-z]?) \|", register, re.MULTILINE))
        self.assertEqual(set(self.manifest["source_ids"]), registered)
        self.assertEqual(len(self.manifest["source_ids"]), len(registered))

    def test_provisional_manuscripts_keep_publication_reviews_open(self):
        selection = self.manifest["anchor_selection"]
        parts = {part["id"]: part for part in self.manifest["parts"]}
        manuscript_paths = [
            ROOT / selection["revision_path"],
            ROOT / parts["de-efficacia"]["path"],
        ]
        for path in manuscript_paths:
            with self.subTest(path=path):
                self.assertTrue(path.is_file())
                text = path.read_text(encoding="utf-8")
                self.assertIn("provisional", text.lower())
                self.assertIn("not reviewed or approved for publication", text)
                self.assertIn("Publication requirements", text)
        for part_id in ("prologus", "de-efficacia"):
            self.assertEqual(
                parts[part_id]["status"], "provisional-draft-pending-review"
            )
        requirements = self.manifest["publication_requirements"]
        for key in (
            "source_verification",
            "independent_readership",
            "technical_validation",
            "latin_review",
        ):
            self.assertEqual(requirements[key], "pending")
        self.assertEqual(requirements["generated_apparatus"], "paused")
        self.assertEqual(requirements["binding"], "paused")
        self.assertEqual(self.manifest["sequencing_decision"], "ADR-019")
        decisions = (ROOT / "docs/DECISIONS.md").read_text(encoding="utf-8")
        self.assertEqual(decisions.count("## ADR-019:"), 1)
        self.assertIn(
            "supersedes only the sequencing restrictions in ADR-015 through ADR-018",
            decisions,
        )
        for relative in (
            "books/00_prologus/references.json",
            "books/01_de-efficacia/references.json",
        ):
            reference = json.loads((ROOT / relative).read_text(encoding="utf-8"))
            self.assertEqual(reference["status"], "provisional-draft-pending-review")
            self.assertEqual(reference["source_ids"], [])

    def test_objection_history_and_dispositions_are_preserved(self):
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
        self.assertEqual(register.count("**Disposition status:** accepted"), 9)
        self.assertIn(
            "**Author disposition:** Accepted with bridge revision.", register
        )
        self.assertIn(
            "**Author disposition:** Accepted: passion is one axis.", register
        )
        self.assertIn(
            "**Author disposition:** Accepted: add self-objection.", register
        )
        self.assertIn(
            "**Author disposition:** Accepted: preserve open conflict.", register
        )
        self.assertIn(
            "**Author disposition:** Accepted: transcribe with timestamps first.",
            register,
        )
        self.assertIn(
            "**Author disposition:** Accepted: stop architecture at this gate.",
            register,
        )
        self.assertIn(
            "**Author disposition:** Accepted: recruit and record readers.", register
        )
        self.assertIn(
            "**Author disposition:** Accepted: review Latin before binding.", register
        )
        self.assertIn(
            "**Author disposition:** Accepted: obtain qualified independent review.",
            register,
        )
        self.assertIn("**Remaining gate:** No author dispositions remain open.", register)
        decisions = (ROOT / "docs/DECISIONS.md").read_text(encoding="utf-8")
        self.assertIn("## ADR-013: Preserve open conflict", decisions)
        self.assertIn("## ADR-014: Official Thiel transcription", decisions)
        self.assertIn("## ADR-015: Architecture is timeboxed", decisions)
        self.assertIn("## ADR-016: Recruit and record independent", decisions)
        self.assertIn("## ADR-017: Review Latin titles", decisions)
        self.assertIn("## ADR-018: Obtain qualified independent technical review", decisions)
        bridge = (ROOT / "books/00_prologus/alternatives/bridge.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("## Author Self-Objection to This Draft", bridge)
        self.assertIn("Non-canonical note added under O-003", bridge)


if __name__ == "__main__":
    unittest.main()
