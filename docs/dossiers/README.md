# Provisional documentary evidence dossiers

**Status: provisional experiment.** These dossiers organize a documentary
record. They do not verify a source, close a review, validate a technical or
Latin claim, establish independent corroboration, or approve publication.
They do not change the working anchor, manuscript, quotation policy, or outline.

## Create and check a dossier

```sh
python3 tools/evidence_dossier.py init docs/dossiers/example.json
# Fill in the JSON, then:
python3 tools/evidence_dossier.py check docs/dossiers/example.json
python3 tools/evidence_dossier.py render docs/dossiers/example.json
```

`init` refuses to overwrite an existing file. `check` returns status 2 for an
invalid dossier. `render` writes a Markdown reading copy beside the JSON unless
an output path is supplied. [template.json](template.json) is intentionally
empty and does not pass validation until the record is supplied.

## Required distinctions

- `record` identifies who said or did what, the date, location, immediate
  context, and documented consequences. It does not infer motives or inner
  states.
- `source.encounter` records what was actually encountered: inspected primary
  text, inspected translation, inspected secondary report, search preview,
  recollection, or no inspection.
- `claim_check.status` separately records textual, computational, historical,
  empirical, interpretive, or unverified checking. A computational pass never
  promotes a search preview or secondary report into primary inspection.
- `contrary_evidence` preserves qualifying or conflicting records. An empty
  list means none was recorded, not that none exists.
- `unknowns` keeps unresolved questions visible.
- A direct `quotation` requires a timestamp, an inspected transcript, and an
  `inspected-primary` source encounter. Secondary wording remains paraphrase
  with an explicit secondary label.

The validator rejects unknown fields and non-provisional status values. This
keeps the experiment from silently becoming canon or a publication claim.

## Validation

```sh
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

The dossier tests cover valid and empty records, quotation safeguards, separate
source and claim labels, contrary evidence, consequences, unknowns, CLI use,
malformed JSON, and wrong field types. The existing manifest tests also run in
the same command.
