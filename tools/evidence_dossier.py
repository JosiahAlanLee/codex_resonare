#!/usr/bin/env python3
"""Create, validate, and render provisional documentary evidence dossiers."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
from typing import Any


FORMAT = 'codex-resonare-evidence-dossier-0.1'
ENCOUNTERS = {
    'inspected-primary', 'inspected-translation', 'inspected-secondary',
    'search-preview', 'recalled', 'not-inspected',
}
CHECKS = {'textual', 'computational', 'historical', 'empirical', 'interpretive', 'unverified'}
ROOT_FIELDS = {
    'format', 'status', 'id', 'subject', 'claim', 'record', 'source',
    'claim_check', 'contrary_evidence', 'quotation', 'unknowns',
}


class DossierError(ValueError):
    """A dossier does not satisfy the provisional evidence contract."""


def template() -> dict[str, Any]:
    return {
        'format': FORMAT,
        'status': 'provisional',
        'id': '',
        'subject': '',
        'claim': '',
        'record': {
            'speaker': '', 'date': '', 'location': '', 'context': '',
            'action': '', 'consequences': [],
        },
        'source': {'url': '', 'encounter': 'not-inspected', 'inspected_at': '', 'notes': ''},
        'claim_check': {'status': 'unverified', 'notes': ''},
        'contrary_evidence': [],
        'quotation': {'text': '', 'timestamp': '', 'transcript_inspected': False},
        'unknowns': [],
    }


def _exact_fields(value: Any, expected: set[str], where: str, errors: list[str]) -> bool:
    if not isinstance(value, dict):
        errors.append(f'{where} must be an object')
        return False
    missing = sorted(expected - set(value))
    extra = sorted(set(value) - expected)
    if missing:
        errors.append(f'{where} missing fields: {", ".join(missing)}')
    if extra:
        errors.append(f'{where} unknown fields: {", ".join(extra)}')
    return not missing and not extra


def _text(value: Any, where: str, errors: list[str], required: bool = True) -> None:
    if not isinstance(value, str) or (required and not value.strip()):
        errors.append(f'{where} must be a nonempty string' if required else f'{where} must be a string')


def _string_list(value: Any, where: str, errors: list[str]) -> None:
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        errors.append(f'{where} must be an array of strings')


def validate(document: Any) -> list[str]:
    errors: list[str] = []
    if not _exact_fields(document, ROOT_FIELDS, 'dossier', errors):
        return errors
    if document['format'] != FORMAT:
        errors.append(f'format must be {FORMAT}')
    if document['status'] != 'provisional':
        errors.append('status must be provisional; this tool does not canonize evidence')
    if not isinstance(document['id'], str) or not re.fullmatch(r'[a-z0-9][a-z0-9-]*', document['id']):
        errors.append('id must use lowercase letters, numbers, and interior hyphens')
    for field in ('subject', 'claim'):
        _text(document[field], field, errors)

    record = document['record']
    if _exact_fields(record, {'speaker', 'date', 'location', 'context', 'action', 'consequences'}, 'record', errors):
        for field in ('speaker', 'date', 'context', 'action'):
            _text(record[field], f'record.{field}', errors)
        _text(record['location'], 'record.location', errors, required=False)
        _string_list(record['consequences'], 'record.consequences', errors)

    source = document['source']
    if _exact_fields(source, {'url', 'encounter', 'inspected_at', 'notes'}, 'source', errors):
        for field in ('url', 'inspected_at', 'notes'):
            _text(source[field], f'source.{field}', errors, required=False)
        if isinstance(source['url'], str) and source['url'] and not source['url'].startswith('https://'):
            errors.append('source.url must use https')
        encounter = source['encounter']
        if not isinstance(encounter, str) or encounter not in ENCOUNTERS:
            errors.append('source.encounter is not a recognized source-encounter label')
        inspected_at = source['inspected_at']
        if isinstance(encounter, str) and encounter.startswith('inspected-') and (
                not isinstance(inspected_at, str) or not inspected_at.strip()):
            errors.append('source.inspected_at is required for an inspected source')

    check = document['claim_check']
    if _exact_fields(check, {'status', 'notes'}, 'claim_check', errors):
        if not isinstance(check['status'], str) or check['status'] not in CHECKS:
            errors.append('claim_check.status is not a recognized claim-check label')
        _text(check['notes'], 'claim_check.notes', errors, required=False)

    contrary = document['contrary_evidence']
    if not isinstance(contrary, list):
        errors.append('contrary_evidence must be an array')
    else:
        for index, item in enumerate(contrary):
            where = f'contrary_evidence[{index}]'
            if _exact_fields(item, {'claim', 'source', 'encounter'}, where, errors):
                _text(item['claim'], f'{where}.claim', errors)
                _text(item['source'], f'{where}.source', errors)
                if not isinstance(item['encounter'], str) or item['encounter'] not in ENCOUNTERS:
                    errors.append(f'{where}.encounter is not recognized')

    quotation = document['quotation']
    if _exact_fields(quotation, {'text', 'timestamp', 'transcript_inspected'}, 'quotation', errors):
        _text(quotation['text'], 'quotation.text', errors, required=False)
        _text(quotation['timestamp'], 'quotation.timestamp', errors, required=False)
        if type(quotation['transcript_inspected']) is not bool:
            errors.append('quotation.transcript_inspected must be boolean')
        quotation_text = quotation['text'] if isinstance(quotation['text'], str) else ''
        timestamp = quotation['timestamp'] if isinstance(quotation['timestamp'], str) else ''
        if quotation_text.strip():
            if not timestamp.strip():
                errors.append('a direct quotation requires a timestamp')
            if quotation['transcript_inspected'] is not True:
                errors.append('a direct quotation requires an inspected transcript')
            if isinstance(source, dict) and source.get('encounter') != 'inspected-primary':
                errors.append('a direct quotation requires inspected-primary source encounter')
        elif quotation['transcript_inspected']:
            errors.append('transcript_inspected cannot be true when quotation.text is empty')

    _string_list(document['unknowns'], 'unknowns', errors)
    return errors


def require_valid(document: Any) -> None:
    errors = validate(document)
    if errors:
        raise DossierError('\n'.join(f'- {error}' for error in errors))


def load(path: str | Path) -> dict[str, Any]:
    source = Path(path)
    try:
        document = json.loads(source.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError) as exc:
        raise DossierError(f'{source}: {exc}') from exc
    require_valid(document)
    return document


def render(document: dict[str, Any]) -> str:
    require_valid(document)
    record = document['record']
    source = document['source']
    check = document['claim_check']
    quotation = document['quotation']
    lines = [
        f"# Evidence dossier: {document['id']}", '',
        '**Provisional evidence organizer.** This is not source verification, independent review, technical validation, or publication approval.', '',
        f"- Subject: {document['subject']}",
        f"- Claim: {document['claim']}", '',
        '## Documented record', '',
        f"- Speaker or actor: {record['speaker']}",
        f"- Date: {record['date']}",
        f"- Location: {record['location'] or 'Not recorded'}",
        f"- Context: {record['context']}",
        f"- Statement or action: {record['action']}",
        '- Documented consequences:', *['  - ' + item for item in record['consequences']],
        '', '## Source encounter', '',
        f"- Label: `{source['encounter']}`",
        f"- URL: {source['url'] or 'Not recorded'}",
        f"- Inspected at: {source['inspected_at'] or 'Not inspected'}",
        f"- Notes: {source['notes'] or 'None'}",
        '', '## Claim check', '',
        f"- Label: `{check['status']}`",
        f"- Notes: {check['notes'] or 'None'}",
        '- These labels are separate. A computational pass does not promote a preview or secondary report into primary inspection.',
        '', '## Contrary evidence', '',
    ]
    if document['contrary_evidence']:
        for item in document['contrary_evidence']:
            lines.extend([f"- Claim: {item['claim']}", f"  Source: {item['source']}", f"  Encounter: `{item['encounter']}`"])
    else:
        lines.append('- None recorded. This absence is not evidence that contrary evidence does not exist.')
    lines.extend(['', '## Quotation', ''])
    if quotation['text']:
        lines.extend([f"> {quotation['text']}", '', f"Timestamp: {quotation['timestamp']}; transcript inspected: yes."])
    else:
        lines.append('No direct quotation recorded.')
    lines.extend(['', '## Unknowns', ''])
    lines.extend(['- ' + item for item in document['unknowns']] or ['- None recorded.'])
    return '\n'.join(lines) + '\n'


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    for name in ('init', 'check', 'render'):
        command = sub.add_parser(name)
        command.add_argument('path', type=Path)
        if name == 'render':
            command.add_argument('output', type=Path, nargs='?')
    args = parser.parse_args(argv)
    try:
        if args.command == 'init':
            if args.path.exists():
                raise DossierError(f'{args.path} already exists')
            args.path.parent.mkdir(parents=True, exist_ok=True)
            args.path.write_text(json.dumps(template(), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
            print(f'Created provisional template: {args.path}')
            return 0
        document = load(args.path)
        if args.command == 'check':
            print(f"Valid provisional dossier: {document['id']}")
            return 0
        output = args.output or args.path.with_suffix('.md')
        output.write_text(render(document), encoding='utf-8')
        print(f'Rendered: {output}')
        return 0
    except (DossierError, OSError) as exc:
        parser.exit(2, f'evidence-dossier: {exc}\n')


if __name__ == '__main__':
    raise SystemExit(main())
