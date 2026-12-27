"""Validate the entire emitted XML stream (including malformed late bytes)."""
from pathlib import Path
import tempfile
import sys
import unittest
from xml.etree import ElementTree as ET
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import convert


class ParserTests(unittest.TestCase):
    def test_validation_does_not_retain_a_second_full_markup_tree(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);source=base/'input'
            # Last record is Latin-1. Input encoding fallback and source byte
            # counts must apply to the entire file rather than individual lines.
            data='synth,invented\r\nSYNTH,synth\r\ncafé,synth'.encode('latin-1')
            source.write_bytes(data)
            with patch.object(ET,'parse', side_effect=AssertionError('full DOM allocated')):
                result=convert.convert(source,base/'output',strict=False)
            self.assertEqual((result['headwords'],result['linked_associations'],result['source_bytes']),(3,2,len(data)))
            self.assertIn('café',(base/'output/Moby.xml').read_text())

    def test_namespace_and_malformed_tail_are_not_ignored(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'fake.xml'
            f.write_bytes((convert.XML_HEADER + '<entry/><d:entry/>' + ' '*300000 + convert.XML_FOOTER).encode())
            self.assertEqual(convert.count_xml_entries(f),1)
            with f.open('ab') as out:out.write(b'<broken')
            with self.assertRaises(ET.ParseError):convert.count_xml_entries(f)
