"""Exhaustively compare diagnostics with complete reads and projected outputs."""
import csv
import io
import shutil
import subprocess
import sys
import tempfile
import unittest
from itertools import product, combinations
from pathlib import Path
from unittest.mock import patch

import check
import trials


def completions(pattern, decoded):
    unknown = [i for i, bit in enumerate(pattern) if bit == '?']
    for choices in product('01', repeat=len(unknown)):
        word = list(pattern)
        for i, bit in zip(unknown, choices):
            word[i] = bit
        label = decoded[''.join(word)]
        if label is not None:
            yield word, label


def minimum(pattern, accepted):
    """Independent oracle using the set of fully specified received words."""
    unknown = [i for i, bit in enumerate(pattern) if bit == '?']
    for n in range(len(unknown)+1):
        for selected in combinations(unknown, n):
            outputs = {}
            for word, label in accepted:
                key = ''.join(word[i] for i in selected)
                if outputs.setdefault(key, label) != label:
                    break
            else:
                return [i+1 for i in selected]


class Study(unittest.TestCase):
    def test_all_display_words(self):
        for arm in check.BUILDS + check.CONTROLS:
            book = {r['bits']:r['output'] for r in check.published_rows(arm)}
            width = len(next(iter(book)))
            decoded = {}
            for bits in map(''.join, product('01', repeat=width)):
                value = decoded[bits] = check.decode(book, bits)
                self.assertEqual(check.explain(book, bits)['output'], value)
            if width == 7:
                for pattern in map(''.join, product('01?', repeat=7)):
                    accepted = list(completions(pattern, decoded))
                    result = check.explain(book, pattern)
                    self.assertEqual({item['output'] for item in result['candidates']},
                                     {value for _, value in accepted})
                    self.assertEqual(result['reread'], minimum(pattern, accepted))
            else:
                self.assertEqual(check.explain(book, '?'*width)['reread'], list(range(1, 13)))

    def test_unavailable_and_aliased(self):
        self.assertIsNone(check.decode({'0000000': '-'}, '000000?'))
        direct = {r['bits']:r['output'] for r in check.published_rows('exact')}
        result = check.explain(direct, '01?0110')
        self.assertEqual(result['reread'], [3])
        self.assertEqual({c['output']:c['differs'] for c in result['candidates']}, {'ABA':[1], 'BAA':[6]})
        self.assertIsNone(result['output'])
        self.assertEqual(check.explain(direct, '1111111')['status'], 'reject')
        for invalid in ('', '100110', '010x110'):
            with self.assertRaises(ValueError):
                check.explain(direct, invalid)
        ring = {r['bits']:r['output'] for r in check.published_rows('ring')}
        self.assertEqual(check.explain(ring, '0011001')['output'], 'blue')

    def test_bad_binary_fields_stop_the_cli_without_writing_scores(self):
        for sheet, field, value in [('strokes', 'assisted', 'foo'), ('reset', 'zero_bits', '01?01'),
                                    ('reader', 'bits', '001?011'), ('metrology', 'optical_bits', '10')]:
            with self.subTest(field=field), tempfile.TemporaryDirectory() as tmp:
                root = shutil.copytree('protocol/fixture', Path(tmp)/'fixture')
                path = root/(sheet+'.csv')
                rows = trials.load(path)
                rows[0][field] = value
                with path.open('w', newline='') as stream:
                    writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
                    writer.writeheader()
                    writer.writerows(rows)
                before = path.read_bytes()
                result = subprocess.run([sys.executable, '-B', '-S', 'trials.py', 'summary',
                                         str(root), 'fixture'], text=True, capture_output=True)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, '')
                self.assertIn(f'{sheet}.csv {field}', result.stderr)
                self.assertNotIn('Traceback', result.stderr)
                self.assertEqual(before, path.read_bytes())

    def test_lookup_and_forms(self):
        bad = Path('builds/exact/decode.csv').read_text().replace('ABA,1100110', 'BAA,1100110')
        original = Path.open

        def changed(path, *args, **kwargs):
            if path.name == 'decode.csv':
                return io.StringIO(bad)
            return original(path, *args, **kwargs)

        with patch.object(Path, 'open', changed):
            with self.assertRaisesRegex(ValueError, 'verify exact'):
                check.published_rows('exact')
            with self.assertRaisesRegex(ValueError, 'verify exact'):
                trials.score(Path('protocol/example'), 'exact')
        for csv in ('crop,bits,id\na,0000000,x', 'crop,bits,bits\na,1111111,0000000',
                    'crop,bits\na,0000000,x', 'crop,bits\na'):
            with patch.object(Path, 'open', return_value=io.StringIO(csv)):
                with self.assertRaisesRegex(ValueError, 'reader.csv'):
                    trials.load(Path('reader.csv'))
        for invalid in ('1_0', 'NaN', 'inf'):
            with self.assertRaises(ValueError):
                trials.number(invalid)


if __name__ == '__main__':
    unittest.main()
