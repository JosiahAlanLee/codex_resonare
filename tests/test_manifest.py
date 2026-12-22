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

    def test_manifest_parts_are_existing_manuscripts_without_fixed_orders(self):
        self.assertEqual(
            self.manifest["workflow"]["manifest_parts_scope"],
            "existing-manuscripts-only",
        )
        self.assertTrue(self.manifest["parts"])
        self.assertEqual(
            {part["id"] for part in self.manifest["parts"]},
            {"prologus", "de-efficacia"},
        )
        for part in self.manifest["parts"]:
            with self.subTest(part=part["id"]):
                self.assertNotIn("order", part)
                self.assertEqual(part["status"], "provisional-draft-pending-review")
                self.assertTrue((ROOT / part["path"]).is_file())

    def test_every_part_has_a_question(self):
        for part in self.manifest["parts"]:
            with self.subTest(part=part["id"]):
                self.assertTrue(part["question"].strip())

    def test_working_relationship_is_labeled_provisional(self):
        self.assertTrue(self.manifest["standalone"])
        self.assertEqual(self.manifest["standalone_status"], "working-premise-only")
        self.assertEqual(
            self.manifest["relationship_to_previous_codices"],
            "formal-dialogue",
        )
        self.assertEqual(
            self.manifest["relationship_status"], "working-premise-only"
        )

    def test_policy_force_is_explicit(self):
        policies = self.manifest["policies"]
        self.assertTrue(policies["manuscript_first"])
        self.assertFalse(policies["real_people_as_fictional_speakers"])
        self.assertFalse(policies["thiel_as_single_thesis"])
        self.assertFalse(policies["hidden_authoritative_ending"])
        self.assertTrue(policies["append_only_objections"])
        self.assertFalse(policies["model_agreement_as_independent_corroboration"])
        self.assertEqual(
            self.manifest["policy_status"],
            {
                "manuscript_first": "working-preference-only",
                "real_people_as_fictional_speakers": "vetted-quotation-safeguard",
                "thiel_as_single_thesis": "working-preference-only",
                "hidden_authoritative_ending": "working-formal-preference",
                "append_only_objections": "vetted-history-safeguard-outline-editable",
                "model_agreement_as_independent_corroboration": "vetted-evidence-safeguard",
            },
        )

    def test_proposal_documents_exist(self):
        for relative in (
            "docs/OUTLINE.md",
            "docs/CONCEPT.md",
            "docs/ARCHITECTURE.md",
            "docs/SOURCES.md",
            "docs/DECISIONS.md",
            "docs/ANCHOR-COMPARISON.md",
            "docs/objections/register.md",
        ):
            with self.subTest(document=relative):
                self.assertTrue((ROOT / relative).is_file())

    def test_anchor_is_provisional_and_candidates_are_preserved(self):
        self.assertEqual(self.manifest["narrative_anchor"], "The Bridge That Held")
        selection = self.manifest["anchor_selection"]
        self.assertEqual(selection["status"], "provisional-pending-review")
        self.assertTrue(selection["changes_require_explicit_approval"])
        self.assertEqual(
            selection["revision_status"], "provisional-draft-pending-review"
        )
        self.assertEqual(
            selection["publication_status"],
            "reviews-pending-explicit-publication-approval",
        )
        self.assertTrue((ROOT / selection["revision_path"]).is_file())
        candidates = self.manifest["narrative_anchor_candidates"]
        self.assertEqual(len(candidates), 2)
        for candidate in candidates:
            with self.subTest(candidate=candidate["title"]):
                self.assertTrue((ROOT / candidate["path"]).is_file())
        by_title = {candidate["title"]: candidate for candidate in candidates}
        self.assertEqual(
            by_title["The Bridge That Held"]["status"],
            "working-anchor-provisional-revision-pending-review",
        )
        self.assertEqual(
            by_title["The Bell That Worked"]["status"],
            "complete-short-alternative-draft-preserved",
        )

    def test_manifest_source_ids_match_source_register(self):
        register = (ROOT / "docs/SOURCES.md").read_text(encoding="utf-8")
        registered = set(re.findall(r"^\| (S\d{2}[a-z]?) \|", register, re.MULTILINE))
        self.assertEqual(set(self.manifest["source_ids"]), registered)
        self.assertEqual(len(self.manifest["source_ids"]), len(registered))

    def test_editable_outline_workflow_is_explicit(self):
        workflow = self.manifest["workflow"]
        self.assertEqual(workflow["outline_status"], "editable-working-outline")
        self.assertFalse(workflow["outline_changes_require_adr"])
        self.assertEqual(workflow["objection_history"], "append-only")
        self.assertEqual(workflow["outline_history"], "editable")
        self.assertEqual(
            set(workflow["explicit_approval_required_for"]),
            {"anchor", "quotation-policy", "review-requirements", "publication"},
        )
        experiments = workflow["provisional_experiments"]
        self.assertEqual(
            experiments["generated_apparatus"], "allowed-as-narrow-ADR-019-exception"
        )
        self.assertEqual(experiments["binding"], "allowed-as-narrow-ADR-019-exception")
        self.assertFalse(experiments["publication_allowed"])
        self.assertFalse(experiments["reviews_marked_complete"])
        outline = (ROOT / workflow["outline_path"]).read_text(encoding="utf-8")
        self.assertIn("Routine outline edits do not require an ADR", outline)
        self.assertIn("Objection history remains append-only", outline)
        decisions = (ROOT / "docs/DECISIONS.md").read_text(encoding="utf-8")
        self.assertEqual(
            decisions.count("## 2026-12-22 | Author vetting review and editable-outline addendum"),
            1,
        )
        self.assertIn("Narrow exception to ADR-019", decisions)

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
        requirements = self.manifest["publication_requirements"]
        for key in (
            "source_verification",
            "independent_readership",
            "technical_validation",
        ):
            self.assertEqual(requirements[key], "pending-publication-gate-only")
        self.assertEqual(requirements["latin_review"], "pending-before-binding-only")
        self.assertEqual(requirements["publication"], "explicit-approval-required")
        self.assertEqual(
            requirements["generated_apparatus"], "provisional-experiments-allowed"
        )
        self.assertEqual(requirements["binding"], "provisional-experiments-allowed")
        self.assertEqual(
            self.manifest["sequencing_decision"],
            "ADR-019 with 2026-12-22 author review addendum",
        )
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
        register = (ROOT / "docs/objections/register.md").read_text(encoding="utf-8")
        ids = re.findall(r"^## (O-\d{3})$", register, flags=re.MULTILINE)
        statuses = re.findall(r"^\*\*Status:\*\* (\w+)$", register, flags=re.MULTILINE)
        self.assertGreaterEqual(len(ids), 1)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(statuses), len(ids))
        self.assertTrue(all(status == "open" for status in statuses))
        self.assertEqual(register.count("**Disposition status:** accepted"), 9)
        for disposition in (
            "**Author disposition:** Accepted with bridge revision.",
            "**Author disposition:** Accepted: passion is one axis.",
            "**Author disposition:** Accepted: add self-objection.",
            "**Author disposition:** Accepted: preserve open conflict.",
            "**Author disposition:** Accepted: transcribe with timestamps first.",
            "**Author disposition:** Accepted: stop architecture at this gate.",
            "**Author disposition:** Accepted: recruit and record readers.",
            "**Author disposition:** Accepted: review Latin before binding.",
            "**Author disposition:** Accepted: obtain qualified independent review.",
            "**Remaining gate:** No author dispositions remain open.",
            "## Provisional manuscript revision evidence",
        ):
            self.assertIn(disposition, register)
        self.assertIn("## Author vetting review evidence", register)
        for relative in (
            "books/00_prologus/alternatives/the-last-crossing.md",
            "books/00_prologus/alternatives/the-price-of-thursday.md",
        ):
            self.assertTrue((ROOT / relative).is_file())
        outline = (ROOT / "docs/OUTLINE.md").read_text(encoding="utf-8")
        self.assertIn("Preserved review prompts, not outline entries", outline)
        self.assertIn("the-last-crossing.md", outline)
        self.assertIn("the-price-of-thursday.md", outline)
        decisions = (ROOT / "docs/DECISIONS.md").read_text(encoding="utf-8")
        for heading in (
            "## ADR-013: Preserve open conflict",
            "## ADR-014: Official Thiel transcription",
            "## ADR-015: Architecture is timeboxed",
            "## ADR-016: Recruit and record independent",
            "## ADR-017: Review Latin titles",
            "## ADR-018: Obtain qualified independent technical review",
        ):
            self.assertIn(heading, decisions)
        bridge = (ROOT / "books/00_prologus/alternatives/bridge.md").read_text(encoding="utf-8")
        self.assertIn("## Author Self-Objection to This Draft", bridge)
        self.assertIn("Non-canonical note added under O-003", bridge)

    def test_review_addendum_records_current_dispositions(self):
        decisions = (ROOT / "docs/DECISIONS.md").read_text(encoding="utf-8")
        expected = {
            "ADR-001": "Working premise only",
            "ADR-002": "Working preference only",
            "ADR-003": "Working preference only",
            "ADR-004": "Vetted quotation safeguard",
            "ADR-005": "Working formal preference",
            "ADR-006": "Vetted history safeguard; outline editable",
            "ADR-007": "Vetted evidence safeguard",
            "ADR-008": "Historical only",
            "ADR-009": "Superseded; historical only",
            "ADR-010": "Anchor provisional pending review",
            "ADR-011": "Working philosophical premise",
            "ADR-012": "Working literary practice",
            "ADR-013": "Working literary requirement",
            "ADR-014": "Working preference only",
            "ADR-015": "Working scope preference",
            "ADR-016": "Publication gate only",
            "ADR-017": "Before binding only",
            "ADR-018": "Publication gate only",
            "ADR-019": "Limited drafting authorization retained; narrow experiment exception",
        }
        for adr, disposition in expected.items():
            with self.subTest(adr=adr):
                self.assertIn(f"| {adr} | {disposition} |", decisions)


if __name__ == "__main__":
    unittest.main()
