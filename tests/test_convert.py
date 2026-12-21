import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
from convert import convert

NS = {'d': 'http://www.apple.com/DTDs/DictionaryService-1.0.rng',
      'h': 'http://www.w3.org/1999/xhtml'}


class ConverterTests(unittest.TestCase):
    def test_escaping_unicode_and_multiline(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / 'sample.txt').write_text(
                'frill, adornment, elaborate, makes & takes\n'
                'melancholy, sadness, sorrow, "dark" <night>\n',
                encoding='utf-8',
            )
            stats = convert(root / 'sample.txt', root / 'out', strict=False)
            self.assertEqual(stats['source_records'], 2)
            self.assertEqual(stats['headwords'], 2)
            self.assertEqual(stats['associations'], 6)
            x = (root / 'out/Moby.xml').read_text(encoding='utf-8')
            self.assertIn('makes &amp; takes', x)
            self.assertIn('&lt;night&gt;', x)
            self.assertEqual(len(list(ET.parse(root / 'out/Moby.xml').getroot())), 2)
            self.assertEqual(
                json.loads((root / 'out/source-statistics.json').read_text())['headwords'],
                2,
            )

    def test_merge_exact_duplicates_and_link_homographs(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / 'dup.txt').write_text(
                'cackle, cluck, peep, peep, cackle\n'
                'cackle, laugh, giggle, Cackle\n'
                'lady, woman, Lady\n'
                'Lady, noblewoman, gentlewoman, lady\n',
                encoding='utf-8',
            )
            stats = convert(root / 'dup.txt', root / 'out', strict=False)
            self.assertEqual(stats['source_records'], 4)
            self.assertEqual(stats['headwords'], 3)
            self.assertEqual(stats['merged_exact_duplicates'], ['cackle'])
            self.assertEqual(stats['homograph_pairs'], 1)
            self.assertEqual(stats['internal_duplicates_removed'], 1)
            # cackle exact self-ref + case-only Cackle self-ref (no 'Cackle' headword)
            self.assertEqual(stats['self_references_removed'], 2)

            xml = (root / 'out/Moby.xml').read_text(encoding='utf-8')
            self.assertIn('Group 1 · 2 terms', xml)
            self.assertIn('Group 2 · 2 terms', xml)
            self.assertIn('Also see: <a href="x-dictionary:r:moby_00003">Lady</a>', xml)
            self.assertIn('Also see: <a href="x-dictionary:r:moby_00002">lady</a>', xml)

            # Verify every x-dictionary:r: link target resolves to a real entry ID.
            tree = ET.parse(root / 'out/Moby.xml')
            ids = {el.attrib['id'] for el in tree.findall('.//d:entry', NS)}
            targets = re.findall(r'x-dictionary:r:(moby_\d+)', xml)
            self.assertTrue(targets)
            self.assertTrue(set(targets).issubset(ids))

    def test_case_insensitive_sort_and_letter_grouping(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            terms = [f'Word{i:02d}' for i in range(1, 35)] + [f'apple{i:02d}' for i in range(1, 35)]
            (root / 'big.txt').write_text(
                'bigword, ' + ', '.join(terms) + '\n',
                encoding='utf-8',
            )
            stats = convert(root / 'big.txt', root / 'out', strict=False)
            self.assertEqual(stats['associations'], 68)
            xml = (root / 'out/Moby.xml').read_text(encoding='utf-8')
            self.assertIn('<span class="alpha">A</span>', xml)
            self.assertIn('<span class="alpha">W</span>', xml)
            # 'apple01' must appear before 'Word01' after case-insensitive sorting.
            self.assertLess(xml.index('apple01'), xml.index('Word01'))

    def test_dark_mode_css_present(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / 'sample.txt').write_text('quiet, calm, still\n', encoding='utf-8')
            convert(root / 'sample.txt', root / 'out', strict=False)
            css = (root / 'out/Moby.css').read_text(encoding='utf-8')
            self.assertIn('prefers-color-scheme: dark', css)

    def test_rejects_partial_source(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / 'partial.txt').write_text('a, b\n', encoding='ascii')
            with self.assertRaisesRegex(ValueError, '30,260'):
                convert(root / 'partial.txt', root / 'out')

    def test_rejects_bad_record(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / 'bad.txt').write_text('missing terms\n', encoding='ascii')
            with self.assertRaisesRegex(ValueError, 'Malformed'):
                convert(root / 'bad.txt', root / 'out', strict=False)


if __name__ == '__main__':
    unittest.main()
