# Repository and Artifact Architecture

**Version:** 0.4.0 author review addendum<br>
**Date:** 2026-12-22  
**Status:** Editable outline; provisional manuscripts and experiments; publication approval pending

## 1. Purpose

The repository makes the work inspectable without allowing the inspection apparatus to become the work. Manuscript, sources, objections, and explicit decisions remain primary. Generated plates, audio, ciphers, and binding may be explored only as labeled provisional experiments under the narrow ADR-019 exception. They are not publication evidence and do not prescribe an outline sequence.

## 2. Non-goals for the present phase

- No complete book manifest presented as finished literature.
- No generated artwork used as documentary evidence.
- No audio or score presented as heard or independently reviewed.
- No working preference presented as a vetted constraint.
- No toolchain presented as required by a fixed phase sequence.
- No operational or ethical claim validated merely because a test passes.
- No historical repository decision presented as current outline authority.

## 3. Workflow, not outline sequence

These workflow labels can overlap. They do not prescribe the order of outline entries.

| Work | Current rule |
|---|---|
| Routine outline edit | Edit [OUTLINE.md](OUTLINE.md) directly. No ADR, manifest edit, or objection disposition is required. |
| Existing manuscript drafting | ADR-019's limited authorization for the provisional prologue and Book I remains. |
| Generated apparatus or binding | Provisional experiments are allowed as a narrow ADR-019 exception. Label them and keep them non-canonical. |
| Anchor or quotation-policy change | Explicit author approval and a dated addendum are required. |
| Review-requirement change | Explicit author approval and a dated addendum are required. |
| Publication | Explicit author approval plus applicable source, readership, technical, and Latin review evidence is required. |

Source verification, independent readership, and technical validation are publication gates only. Competent Latin review is required before binding only. No experiment closes a review or validates a technical or Latin claim.

**Current artifact status:** Both alternative prologues, the [anchor comparison](ANCHOR-COMPARISON.md), priority source updates, objection addenda, two Vell review prompts, a [provisional revised bridge prologue](../books/00_prologus/manuscript/prologus.md), and a [provisional Book I](../books/01_de-efficacia/manuscript/reading-edition.md) exist. The Vell prompts circulate solely as review prompts, not as candidate prologues or chapters. The original bridge alternative and its self-objection remain preserved. The revised manuscripts remain subject to review and revision.

## 4. Current tree

```text
README.md
codex.json
.github/
  PULL_REQUEST_TEMPLATE.md
docs/
  OUTLINE.md
  CONCEPT.md
  ANCHOR-COMPARISON.md
  ARCHITECTURE.md
  SOURCES.md
  DECISIONS.md
  dossiers/
    README.md
    template.json
  objections/
    register.md
books/
  00_prologus/
    alternatives/
      bell.md
      bridge.md
      the-last-crossing.md
      the-price-of-thursday.md
    manuscript/
      prologus.md
    references.json
  01_de-efficacia/
    manuscript/
      reading-edition.md
    references.json
tests/
  test_manifest.py
  test_evidence_dossier.py
tools/
  evidence_dossier.py
```

Future paths are created only when needed. Their names do not reserve a book number, impose an order, or approve an outline entry. The two Vell files remain preserved review prompts and are not manifest parts.

## 5. Manifest contract

`codex.json` is the machine-readable index of the **two current manuscript parts only**. Future ideas belong in `docs/OUTLINE.md`, not in `parts`.

It records:

- Title, version, date, and status.
- The standalone and formal-dialogue relationship as working premises.
- The central question, provisional anchor, two preserved candidate paths, and revision status.
- Explicit policies paired with `policy_status`, distinguishing working preferences from vetted safeguards.
- Existing parts with stable IDs, provisional status, questions, paths, and no fixed `order` fields.
- The editable outline path, existing-manuscripts-only scope, explicit-approval categories, append-only objection history, and narrow experiment exception.
- Publication-only review gates, the before-binding Latin gate, and explicit publication approval.

Current tests require unique IDs, existing manuscript paths, nonempty questions, explicit policy force, existing proposal and candidate documents, a provisional bridge anchor, preservation of the original objection statuses and nine appended acceptances, both Vell review prompts, the self-objection, ADR-013 through ADR-019, the dated author-review addendum, provisional prologue and Book I files, publication gates, the experiment exception, and exact agreement between manifest source IDs and the source register. Routine outline edits do not require a manifest edit or test change unless the workflow rules themselves change.

## 6. Response-score model

A response-score prototype may be explored only as a labeled provisional generated-apparatus experiment under the narrow ADR-019 exception. It is not required for outline edits or manuscript drafting. Its purpose is to make relations inspectable, not to calculate morality. An illustrative fictional record would have this shape:

```json
{
  "scene_id": "prologus.first-winter",
  "domain": "fiction",
  "act": {
    "agent": "elian-voss",
    "intended_effect": "flood-warning",
    "reported_effect": "eleven people evacuated"
  },
  "responses": [
    {
      "agent": "mara-venn",
      "type": "attention",
      "consent_established": false
    }
  ],
  "costs": [],
  "unknowns": [
    "whether the reported evacuation count is complete"
  ],
  "source": "books/00_prologus/manuscript/prologus.md"
}
```

Required distinctions:

- `intended_effect`, `reported_effect`, and `observed_effect` are different fields.
- `attention`, `imitation`, `accommodation`, and `legitimation` are different response types.
- `consent_established` may be `false` or `unknown`; it may not be inferred from participation.
- Costs and unknowns may remain empty only when the manuscript has actually considered them.
- `domain` must distinguish fiction, historical report, empirical claim, and conceptual model.
- No prototype is a moral calculator, independent evidence, completed technical review, publication approval, or canon by default.

## 7. Evidence and verification labels

Every consequential source claim carries two separate records. The provisional [documentary evidence dossier](dossiers/README.md) experiment provides a validated JSON template and Markdown renderer for these labels. It does not verify a claim, close a review, or become canon.

### Source encounter

- `inspected-primary`
- `inspected-translation`
- `inspected-secondary`
- `search-preview`
- `recalled`
- `not-inspected`

### Claim check

- `textual`: the accessed text contains the attributed statement.
- `computational`: a specified calculation or program check passed.
- `historical`: a historical inference has been separately assessed.
- `empirical`: an empirical design and result have been separately assessed.
- `interpretive`: the claim is an interpretation or proposal.
- `unverified`: no sufficient check has occurred.

A computational pass never changes a `search-preview` encounter into `inspected-primary`. A translation check does not by itself verify the original-language nuance.

## 8. Objection workflow

The register is append-only. Each entry contains:

1. Stable ID and date.
2. Object and location.
3. Objection and significance.
4. Source or reasoning.
5. Status: `open`, `accepted`, `rejected`, or `deferred`.
6. Author disposition, date, and reason.
7. Links to resulting changes, if any.

An accepted objection requires a change or an explanation of why no change is appropriate. A deferred objection requires a reason and a review condition. A rejected objection requires engagement with the reasons, not merely disagreement. No entry is deleted to make the register look complete.

Routine outline edits do not require an objection record or disposition. Objection history remains append-only even though [OUTLINE.md](OUTLINE.md) is editable. Model readings may inform a response but are not independent corroboration.

## 9. Validation plan

Current standard-library Python tests cover:

- Valid JSON, unique part IDs, existing manuscript paths, and no fixed part ordering.
- Nonempty questions and provisional statuses for the two current manuscript parts.
- Working-premises labels and explicit policy force.
- Presence of proposal documents, the editable outline, both alternative prologues, and both Vell review prompts.
- A provisional bridge anchor, two retained candidate files, and a provisional revision path.
- Provisional prologue and Book I files, exactly one ADR-019 decision, publication-only review gates, the before-binding Latin gate, and the narrow experiment exception.
- Exact agreement between manifest source IDs and the source register.
- Unique objection IDs, preserved original statuses, exactly nine appended acceptances for O-001 through O-009, the bridge self-objection, the provisional manuscript revision record, and the author vetting evidence.
- Every current disposition in the dated 2026-12-22 addendum.

Repository checks also parse every JSON file, check relative Markdown links, and scan for forbidden dash characters and repository URI schemes. These checks do not establish literary quality, source completeness, technical plausibility, Latin correctness, or publication readiness.

Later validation may add:

- Response-score schema and relative-link integrity checks in the test suite.
- Derived-artifact provenance checks.
- Manuscript and score divergence checks.
- Quote-to-source checks with timestamps or passage identifiers.
- Explicit reports for checks not run.

## 10. Review and delivery

Feature work occurs on branches and pull requests. The empty repository required one minimal `main` initialization before a base branch existed. That exception is historical under [DECISIONS.md](DECISIONS.md), not current outline authority.

Pull requests must distinguish:

- Work actually performed.
- Sources actually inspected.
- Tests actually run.
- Objections opened or disposed.
- Independent judgment still required.

Re-read the remote branch before pushing because concurrent edits may occur. Integrate those edits rather than overwriting them. Do not merge the pull request or mark a review complete without explicit authorization and dated evidence.
