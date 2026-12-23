import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools import evidence_dossier as dossier


ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / 'tools' / 'evidence_dossier.py'


def valid_document():
    document = dossier.template()
    document.update({
        'id': 'record-example',
        'subject': 'A documented public statement',
        'claim': 'The statement and its documented context can be inspected separately.',
    })
    document['record'].update({
        'speaker': 'Example speaker',
        'date': '2026-01-02',
        'location': 'Example location',
        'context': 'A recorded public interview',
        'action': 'Made a statement later reported by others',
        'consequences': ['A documented response followed'],
    })
    document['source'].update({
        'url': 'https://example.org/record',
        'encounter': 'inspected-primary',
        'inspected_at': '2026-12-23',
        'notes': 'Recording and transcript inspected with immediate context',
    })
    document['claim_check'].update({'status': 'textual', 'notes': 'Wording checked against the transcript'})
    document['contrary_evidence'].append({
        'claim': 'A separate record qualifies the account',
        'source': 'https://example.org/contrary',
        'encounter': 'inspected-secondary',
    })
    document['quotation'].update({
        'text': 'An exact inspected sentence.',
        'timestamp': '00:12:34',
        'transcript_inspected': True,
    })
    document['unknowns'].append('Whether the reported response was complete')
    return document


class EvidenceDossierTests(unittest.TestCase):
    def test_valid_document_passes(self):
        self.assertEqual(dossier.validate(valid_document()), [])

    def test_empty_template_is_not_presented_as_verified(self):
        errors = dossier.validate(dossier.template())
        self.assertTrue(any('subject' in error for error in errors))
        self.assertTrue(any('claim' in error for error in errors))

    def test_direct_quotation_requires_timestamp_transcript_and_primary_source(self):
        document = valid_document()
        document['quotation']['timestamp'] = ''
        document['quotation']['transcript_inspected'] = False
        document['source']['encounter'] = 'search-preview'
        document['source']['inspected_at'] = ''
        errors = dossier.validate(document)
        self.assertTrue(any('timestamp' in error for error in errors))
        self.assertTrue(any('inspected transcript' in error for error in errors))
        self.assertTrue(any('inspected-primary' in error for error in errors))

    def test_computational_check_does_not_promote_source_encounter(self):
        document = valid_document()
        document['quotation'] = {'text': '', 'timestamp': '', 'transcript_inspected': False}
        document['source']['encounter'] = 'search-preview'
        document['source']['inspected_at'] = ''
        document['claim_check']['status'] = 'computational'
        self.assertEqual(dossier.validate(document), [])
        rendered = dossier.render(document)
        self.assertIn('`search-preview`', rendered)
        self.assertIn('`computational`', rendered)
        self.assertIn('does not promote', rendered)

    def test_render_preserves_contrary_evidence_consequences_and_unknowns(self):
        rendered = dossier.render(valid_document())
        for expected in ('A documented response followed', 'A separate record qualifies the account',
                         'Whether the reported response was complete', 'Provisional evidence organizer'):
            self.assertIn(expected, rendered)

    def test_nonprovisional_status_is_rejected(self):
        document = valid_document()
        document['status'] = 'canonical'
        self.assertTrue(any('provisional' in error for error in dossier.validate(document)))

    def test_cli_init_check_and_render(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'record.json'
            initialized = subprocess.run([sys.executable, str(TOOL), 'init', str(path)], capture_output=True, text=True)
            self.assertEqual(initialized.returncode, 0, initialized.stderr)
            path.write_text(json.dumps(valid_document()), encoding='utf-8')
            checked = subprocess.run([sys.executable, str(TOOL), 'check', str(path)], capture_output=True, text=True)
            self.assertEqual(checked.returncode, 0, checked.stderr)
            self.assertIn('Valid provisional dossier: record-example', checked.stdout)
            rendered = subprocess.run([sys.executable, str(TOOL), 'render', str(path)], capture_output=True, text=True)
            self.assertEqual(rendered.returncode, 0, rendered.stderr)
            self.assertTrue(path.with_suffix('.md').is_file())

    def test_wrong_field_types_return_errors_instead_of_crashing(self):
        for section, field in (('source', 'encounter'), ('source', 'inspected_at'),
                               ('claim_check', 'status'), ('quotation', 'text'),
                               ('quotation', 'timestamp')):
            with self.subTest(field=f'{section}.{field}'):
                document = valid_document()
                document[section][field] = ['wrong']
                self.assertTrue(dossier.validate(document))

    def test_malformed_json_has_a_controlled_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'bad.json'
            path.write_text('{bad', encoding='utf-8')
            result = subprocess.run([sys.executable, str(TOOL), 'check', str(path)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn('evidence-dossier:', result.stderr)


if __name__ == '__main__':
    unittest.main()
