from pathlib import Path
import tempfile
import unittest
import sys
import json
import xml.etree.ElementTree as ET
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
from convert import convert

class ConverterTests(unittest.TestCase):
    def test_escaping_unicode_and_multiline(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / 'sample.txt').write_text('frill, adornment, elaborate, makes & takes\nmelancholy, sadness, sorrow, "dark" <night>\n', encoding='utf-8')
            stats = convert(root / 'sample.txt', root / 'out', strict=False)
            self.assertEqual(stats['headwords'], 2)
            self.assertEqual(stats['associations'], 6)
            x = (root / 'out/Moby.xml').read_text(encoding='utf-8')
            self.assertIn('makes &amp; takes', x)
            self.assertIn('&lt;night&gt;', x)
            self.assertEqual(len(list(ET.parse(root / 'out/Moby.xml').getroot())), 2)
            self.assertEqual(json.loads((root / 'out/source-statistics.json').read_text())['headwords'], 2)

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
