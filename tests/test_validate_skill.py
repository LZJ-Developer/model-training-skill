"""The validator must reject broken release artifacts, not just accept this tree."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'validate_skill.py'
SPEC = importlib.util.spec_from_file_location('skill_validation', SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class PackagingValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / 'SKILL.md').write_text('---\nname: model-training\ndescription: Trains biomedical models.\n---\n', encoding='utf-8')

    def tearDown(self):
        self.temp.cleanup()

    def test_valid_local_reference_and_external_link(self):
        (self.root / 'guide.md').write_text('[External](https://example.com/a)\n', encoding='utf-8')
        with (self.root / 'SKILL.md').open('a', encoding='utf-8') as out:
            out.write('[Guide](guide.md#section)\n')
        self.assertEqual(MODULE.validate(self.root), [])

    def test_missing_or_escaping_local_file_rejected(self):
        for target in ['missing.md', '../outside.md']:
            with self.subTest(target=target):
                (self.root / 'broken.md').write_text(f'[Link]({target})\n', encoding='utf-8')
                self.assertTrue(any('missing/escaping' in x for x in MODULE.validate(self.root)))

    def test_local_environment_and_generated_outputs_are_not_package_sources(self):
        for directory in ['.venv/vendor', 'venv/vendor', 'outputs/run', '.git/notes']:
            path = self.root / directory / 'README.md'
            path.parent.mkdir(parents=True)
            path.write_text('[Local artifact](unavailable.svg)\n', encoding='utf-8')
        self.assertEqual(MODULE.validate(self.root), [])
        # Similarly named nested reference folders remain owned documentation.
        path = self.root / 'references' / 'outputs' / 'guide.md'
        path.parent.mkdir(parents=True)
        path.write_text('[Broken package link](missing.md)\n', encoding='utf-8')
        self.assertTrue(any('missing/escaping' in x for x in MODULE.validate(self.root)))

    def test_frontmatter_rejects_invalid_yaml_and_wrong_type(self):
        for value in ['---\nname: [\n---\n', '---\n- item\n---\n', '# no metadata']:
            with self.subTest(value=value):
                (self.root / 'SKILL.md').write_text(value, encoding='utf-8')
                self.assertTrue(MODULE.validate(self.root))

    def test_missing_entry_rejected(self):
        (self.root / 'SKILL.md').unlink()
        self.assertTrue(MODULE.validate(self.root))

    def test_eval_rejects_duplicate_ids_and_bad_rubric(self):
        (self.root / 'evals').mkdir()
        case = {'id': 'one', 'request': 'Review data.', 'rubric': ['Check evidence.']}
        for cases in [[case, case], [{**case, 'rubric': 'not a list'}], [None]]:
            with self.subTest(cases=cases):
                (self.root / 'evals' / 'cases.json').write_text(json.dumps({'cases': cases}), encoding='utf-8')
                self.assertTrue(MODULE.validate(self.root))

    def test_valid_eval_has_no_behavioral_verdict(self):
        (self.root / 'evals').mkdir()
        (self.root / 'evals' / 'cases.json').write_text(json.dumps({'cases': [
            {'id': 'one', 'request': 'Review data.', 'rubric': ['Check evidence.']}
        ]}), encoding='utf-8')
        self.assertEqual(MODULE.validate(self.root), [])


if __name__ == '__main__':
    unittest.main()
