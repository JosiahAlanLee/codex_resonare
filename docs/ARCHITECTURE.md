# Repository and Artifact Architecture

**Version:** 0.2.10 author decision addenda<br>
**Date:** 2026-12-22  
**Status:** Bridge selected; O-001 through O-009 accepted; required reviews pending

## 1. Purpose

The repository should make the work inspectable without allowing the inspection apparatus to become the work. The first architecture therefore prioritizes manuscript, sources, objections, and explicit decisions. Generated plates, audio, ciphers, and binding code are later phases.

## 2. Non-goals for the present phase

- No complete book manifest presented as finished literature.
- No generated artwork used as documentary evidence.
- No audio or score presented as heard or independently reviewed.
- No cipher whose plaintext supplies a hidden authoritative conclusion.
- No PDF toolchain copied from an earlier codex before the new prose requires it.
- No operational or ethical claim validated merely because a test passes.
- No direct feature work on `main` after the minimal initialization required by the empty repository.

## 3. Phase gates

| Phase | Required output | Gate to proceed |
|---|---|---|
| **0. Proposal** | Concept, architecture, source policy, decisions, manifest, initial objections | Author critique and disposition of O-001 through O-009 |
| **1. Dramatic spine** | Two alternative prologues and a comparison, then one revised prologue and Book I after anchor selection and objection dispositions | Author selects an anchor and disposes objections; plain reading preserves conflict; Thiel audio and required sources checked |
| **2. Remaining prose** | Books II to V and a realized responsory | Independent readers identify no character who exists only as a thesis |
| **3. Response apparatus** | Versioned response scores and derived artifacts | Every artifact traces to one canonical source and states its limits |
| **4. Material edition** | Plates, canons, optional cipher, binding | Visual, audio, cipher, and physical checks actually performed |
| **5. Publication review** | Bound candidate and production record | Independent review, open objections disclosed, author decisions recorded |

A phase may return to an earlier phase. Passing a technical test does not waive a literary or ethical gate.

**Current phase 1 status:** Both alternative prologues, the [anchor comparison](ANCHOR-COMPARISON.md), priority source updates, and objection addenda exist. The author selected the bridge and accepted O-001 through O-009. The author-disposition gate is complete, but required independent reader, Latin, technical, and source reviews remain pending. New architecture is stopped while those reviews and source checks are completed. The bridge draft carries a non-canonical self-objection, the sequence must preserve open conflict, and official Thiel transcription is required before direct quotation. The [source register](SOURCES.md) records timed machine output pending a listening check. The two Vell scenes circulate solely as review prompts. O-007 requires independent and affected readers to be recruited and recorded, but no recruitment or review has occurred. Model agreement is not corroboration. O-008 requires competent Latin review before binding with English working titles meanwhile, but no Latin review or reviewer recruitment has occurred and no titles have changed. O-009 requires qualified independent technical review, but no technical review or reviewer recruitment has occurred and no details are validated. The revised canonical prologue, Book I, and generated apparatus have not started.

## 4. Proposed tree

```text
README.md
codex.json
.github/
  PULL_REQUEST_TEMPLATE.md
docs/
  CONCEPT.md
  ANCHOR-COMPARISON.md
  ARCHITECTURE.md
  SOURCES.md
  DECISIONS.md
  objections/
    register.md
books/
  00_prologus/
    alternatives/
      bell.md
      bridge.md
    manuscript/
      prologus.md
    references.json
  01_de-efficacia/
    manuscript/
      reading-edition.md
    references.json
  02_de-passione/
    manuscript/
      reading-edition.md
    references.json
  03_de-consensu/
    manuscript/
      reading-edition.md
    references.json
  04_de-dissonantia/
    manuscript/
      reading-edition.md
    references.json
  05_de-responsione/
    manuscript/
      reading-edition.md
    references.json
  06_responsorium/
    manuscript/
      responsorium.md
    responses/
      README.md
scores/
  response-score.json
schemas/
  response-score.schema.json
src/
  README.md
tests/
  test_manifest.py
```

Phase 0 contained only the proposal documents, manifest, test, and pull-request template. Phase 1 adds the two alternative prologues and anchor comparison. The rest of the tree records intended locations, not a claim that the canonical books or generators already exist.

## 5. Manifest contract

`codex.json` is the small machine-readable index for the proposal. It records:

- Title, version, date, and status.
- The standalone and formal-dialogue relationship.
- The central question, selected narrative anchor, author selection record, two candidate paths, and revision status.
- Explicit policies on manuscript priority, real-person dialogue, Thiel, endings, objections, and model review.
- Ordered parts with stable IDs, status, and a question for each part.

Current tests require unique IDs, contiguous ordering, nonempty questions, planned status, the commissioned relationship, existing proposal and candidate documents, a recorded bridge selection with revision still planned, preservation of the original objection statuses, the appended O-001 through O-009 acceptances, the self-objection, the open-conflict disposition and ADR-013, the transcription-first disposition and ADR-014, the architecture timebox and ADR-015, the reader-recruitment disposition and ADR-016, the Latin-review disposition and ADR-017, the technical-review disposition and ADR-018, and exact agreement between manifest source IDs and the source register. Later phases may extend the manifest only after the required reviews, and may not silently reinterpret these policies.

## 6. Response-score model

A response score is introduced only in phase 3. Its purpose is to make relations inspectable, not to calculate morality. An illustrative fictional record would have this shape:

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

## 7. Evidence and verification labels

Every consequential source claim carries two separate records:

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

## 9. Validation plan

Current standard-library Python tests cover:

- Valid JSON and unique part IDs.
- Contiguous part ordering.
- Nonempty questions and planned status.
- Explicit literature, attribution, ending, and review policies.
- Presence of proposal documents and both alternative prologues.
- A recorded bridge selection, two retained candidate files, and revision still marked planned.
- Exact agreement between manifest source IDs and the source register.
- Unique objection IDs, preserved original statuses, exactly nine appended acceptances for O-001 through O-009, the bridge self-objection, the open-conflict disposition with ADR-013, the transcription-first disposition with ADR-014, the architecture timebox with ADR-015, the reader-recruitment disposition with ADR-016, the Latin-review disposition with ADR-017, and the technical-review disposition with ADR-018.

Phase 1 also checks relative links, JSON parsing, and scans for forbidden dash characters and forbidden repository URI schemes. These checks do not establish literary quality, source completeness, or technical plausibility.

Later validation may add:

- Response-score schema and relative-link integrity checks in the test suite.
- Derived-artifact provenance checks.
- Manuscript and score divergence checks.
- Quote-to-source checks with timestamps or passage identifiers.
- Explicit reports for checks not run.

## 10. Review and delivery

Feature work occurs on branches and pull requests. The empty repository required one minimal `main` initialization before a base branch existed. That exception is recorded in [DECISIONS.md](DECISIONS.md).

Pull requests must distinguish:

- Work actually performed.
- Sources actually inspected.
- Tests actually run.
- Objections opened or disposed.
- Independent judgment still required.

No pull request is merged by the drafting agent without explicit user instruction.
