#!/usr/bin/env python3
"""Generate Apple Dictionary Development Kit XML from Moby Thesaurus II.

The original data contains one comma-separated headword + related terms per line.
Only headwords are indexed; Moby does not distinguish true synonyms from associations.
"""
import argparse
import collections
import html
import json
import plistlib
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

EXPECTED_COUNT = 30260
XML_HEADER = ('<?xml version="1.0" encoding="UTF-8"?>\n'
    '<d:dictionary xmlns="http://www.w3.org/1999/xhtml" '
    'xmlns:d="http://www.apple.com/DTDs/DictionaryService-1.0.rng">\n')
XML_FOOTER = '</d:dictionary>\n'
VALID_XML_CHAR = re.compile('[^\\x09\\x0A\\x0D\\x20-\\uD7FF\\uE000-\\uFFFD\\U00010000-\\U0010FFFF]')


def clean(s):
    return VALID_XML_CHAR.sub('', s.strip())


def convert(source: Path, out_dir: Path, strict: bool = True):
    out_dir.mkdir(parents=True, exist_ok=True)
    source_bytes = source.read_bytes()
    # Moby's distributed dataset is documented as ASCII. Latin-1 is a safe,
    # lossless fallback for occasional legacy 8-bit source variants.
    try:
        txt = source_bytes.decode('utf-8-sig')
    except UnicodeDecodeError:
        txt = source_bytes.decode('latin-1')
    rows = 0
    associations = 0
    unique = set()
    duplicate_headwords = []
    max_associations = 0
    path = out_dir / 'Moby.xml'
    with path.open('w', encoding='utf-8', newline='\n') as f:
        f.write(XML_HEADER)
        for number, record in enumerate(txt.splitlines(), 1):
            if not record.strip():
                continue
            raw = record.split(',')
            head = clean(raw[0])
            terms = [clean(x) for x in raw[1:]]
            terms = [x for x in terms if x]
            if not head or not terms:
                raise ValueError(f'Malformed record on input line {number}: expected headword,terms...')
            if head.casefold() in unique:
                duplicate_headwords.append(head)
            unique.add(head.casefold())
            rows += 1
            associations += len(terms)
            max_associations = max(max_associations, len(terms))
            eh = html.escape(head, quote=True)
            # ID generated from row number, not from untrusted headword characters.
            f.write(f'<d:entry id="moby_{rows:05d}" d:title="{eh}">')
            f.write(f'<d:index d:value="{eh}"/>')
            f.write(f'<h1>{eh}</h1>')
            f.write(f'<p class="count">{len(terms):,} related terms</p>')
            # Compact source: many <span>s make 2.5 million entries expensive.
            # Smaller paragraphs make very long entries readable in Dictionary.
            for start in range(0, len(terms), 45):
                group = ', '.join(terms[start:start+45])
                f.write(f'<p class="terms">{html.escape(group)}</p>')
            f.write('</d:entry>\n')
        f.write(XML_FOOTER)
    if strict and rows != EXPECTED_COUNT:
        path.unlink(missing_ok=True)
        raise ValueError(f'Unexpected {rows:,} Moby records: expected {EXPECTED_COUNT:,}. The downloaded file may be incorrect.')
    meta = {
        'CFBundleDevelopmentRegion': 'English',
        'CFBundleIdentifier': 'org.moby-thesaurus.macos',
        'CFBundleName': 'Moby Thesaurus II',
        'CFBundleShortVersionString': '1.0.0',
        'DCSDictionaryCopyright': 'Moby Thesaurus II data: public domain, grant by Grady Ward (2001).',
        'DCSDictionaryManufacturerName': 'Grady Ward (data); Moby Thesaurus for macOS contributors (conversion)',
        'DCSDictionaryUseSystemAppearance': True,
    }
    with (out_dir / 'Moby.plist').open('wb') as f:
        plistlib.dump(meta, f, fmt=plistlib.FMT_XML)
    (out_dir / 'Moby.css').write_text('''
body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; }
h1 { font-size: 1.32em; margin: 0 0 0.3em; font-weight: 700; }
p.count { color: #777; font-size: 0.78em; margin: 0 0 0.9em; }
p.terms { line-height: 1.55; margin: 0 0 0.65em; overflow-wrap: break-word; }
'''.lstrip(), encoding='utf-8')
    statistics = dict(headwords=rows, unique_headwords=len(unique), associations=associations,
                      max_associations_for_one_headword=max_associations,
                      duplicate_headwords=duplicate_headwords,
                      source_bytes=len(source_bytes),
                      original_data='Moby Thesaurus II, Grady Ward')
    (out_dir / 'source-statistics.json').write_text(json.dumps(statistics, indent=2) + '\n', encoding='utf-8')
    # Parse to prove well-formed XML, even on non-macOS systems.
    tree = ET.parse(path)
    namespace = {'d': 'http://www.apple.com/DTDs/DictionaryService-1.0.rng'}
    count = sum(1 for _ in tree.iterfind('.//d:entry', namespace))
    if count != rows:
        raise ValueError(f'XML entry count {count} != input row count {rows}')
    print(f'Generated {rows:,} Apple Dictionary entries; {associations:,} associations.')
    if duplicate_headwords:
        print(f'Warning: {len(duplicate_headwords)} repeated headwords: {duplicate_headwords[:10]}', file=sys.stderr)
    return statistics


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path, help='Moby original mthesaur.txt')
    p.add_argument('--output', type=Path, default=Path('build/source'))
    p.add_argument('--allow-fixture', action='store_true', help='For automated tests only: skip 30260-headword validation')
    args = p.parse_args()
    convert(args.source, args.output, strict=not args.allow_fixture)

if __name__ == '__main__':
    main()
