#!/usr/bin/env python3
"""Generate Apple Dictionary Development Kit XML from Moby Thesaurus II.

Reads Grady Ward's comma-separated headword + related-term records, merges
exact-case duplicate headwords into labeled sense groups, links homograph pairs
(e.g. lady / Lady), deduplicates and case-insensitively sorts each term list,
removes self-references, groups long entries alphabetically, and turns every
related term that is itself a Moby headword into a clickable x-dictionary:r:
cross-reference.
"""
from __future__ import annotations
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
LETTER_GROUP_THRESHOLD = 60
VERSION = '1.2.0'
XML_HEADER = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<d:dictionary xmlns="http://www.w3.org/1999/xhtml" '
    'xmlns:d="http://www.apple.com/DTDs/DictionaryService-1.0.rng">\n'
)
XML_FOOTER = '</d:dictionary>\n'
VALID_XML_CHAR = re.compile(
    '[^\\x09\\x0A\\x0D\\x20-\\uD7FF\\uE000-\\uFFFD\\U00010000-\\U0010FFFF]'
)

CSS = '''body {
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", sans-serif;
  line-height: 1.55;
  color: #1c1c1e;
  margin: 0;
  padding: 12px 24px 22px;
}
h1 {
  font-size: 1.45em;
  margin: 0 0 0.2em;
  font-weight: 700;
  letter-spacing: -0.015em;
}
p.meta {
  color: #6e6e73;
  font-size: 0.78em;
  margin: 0 0 0.85em;
}
p.seealso {
  color: #6e6e73;
  font-size: 0.82em;
  margin: -0.45em 0 0.9em;
}
p.sense {
  font-size: 0.76em;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: #5e5e63;
  margin: 1.1em 0 0.4em;
  padding-top: 0.55em;
  border-top: 1px solid #e5e5ea;
}
p.terms {
  line-height: 1.65;
  margin: 0 0 0.55em;
  overflow-wrap: break-word;
}
span.alpha {
  display: inline-block;
  min-width: 1.35em;
  text-align: center;
  font-size: 0.72em;
  font-weight: 700;
  color: #48484a;
  background: #f2f2f7;
  border-radius: 4px;
  padding: 0.05em 0.35em;
  margin-right: 0.4em;
  vertical-align: 0.06em;
}
a {
  color: #2f5b8a;
  text-decoration: none;
}
a:hover {
  text-decoration: underline;
}
p.note {
  color: #8e8e93;
  font-size: 0.72em;
  margin: 1.2em 0 0;
  padding-top: 0.5em;
  border-top: 1px solid #e5e5ea;
}
@media (prefers-color-scheme: dark) {
  body {
    color: #f2f2f7;
  }
  p.meta, p.seealso {
    color: #aeaeb2;
  }
  p.sense {
    color: #aeaeb2;
    border-top-color: #3a3a3c;
  }
  span.alpha {
    color: #e5e5ea;
    background: #2c2c2e;
  }
  a {
    color: #8eb8e8;
  }
  p.note {
    color: #8e8e93;
    border-top-color: #3a3a3c;
  }
}
'''


def clean(s: str) -> str:
    return VALID_XML_CHAR.sub('', s.strip())


def letter_bucket(term: str) -> str:
    for ch in term:
        if ch.isalpha():
            return ch.upper()
    return '#'


def render_term(term: str, target_id: str | None) -> str:
    escaped = html.escape(term, quote=False)
    if target_id:
        return f'<a href="x-dictionary:r:{target_id}">{escaped}</a>'
    return escaped


def render_cluster(
    terms: list[str],
    entry_id: str,
    head_exact: str,
    exact_ids: dict[str, str],
    lower_ids: dict[str, str],
    enable_links: bool,
) -> tuple[str, int]:
    parts: list[str] = []
    linked = 0

    def target_for(term: str) -> str | None:
        if not enable_links:
            return None
        tid = exact_ids.get(term)
        if tid is None:
            tid = lower_ids.get(term.casefold())
        if tid == entry_id:
            return None
        return tid

    rendered_pairs = []
    for term in terms:
        tid = target_for(term)
        if tid is not None:
            linked += 1
        rendered_pairs.append((term, render_term(term, tid)))

    if len(rendered_pairs) > LETTER_GROUP_THRESHOLD:
        groups: dict[str, list[str]] = collections.OrderedDict()
        for term, markup in rendered_pairs:
            bucket = letter_bucket(term)
            groups.setdefault(bucket, []).append(markup)
        for bucket, items in groups.items():
            parts.append(
                f'<p class="terms"><span class="alpha">{html.escape(bucket)}</span>'
                f'{", ".join(items)}</p>'
            )
    else:
        markup_list = [markup for _, markup in rendered_pairs]
        parts.append(f'<p class="terms">{", ".join(markup_list)}</p>')
    return ''.join(parts), linked


class _EntryCountTarget:
    """Parse through the footer without building a second copy of the lexicon."""
    ENTRY = '{http://www.apple.com/DTDs/DictionaryService-1.0.rng}entry'

    def __init__(self):
        self.count = 0

    def start(self, tag, attrib):
        if tag == self.ENTRY:
            self.count += 1

    def close(self):
        return self.count


def count_xml_entries(path: Path) -> int:
    parser = ET.XMLParser(target=_EntryCountTarget())
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(256 * 1024), b''):
            parser.feed(chunk)
    return parser.close()


def convert(
    source: Path,
    out_dir: Path,
    strict: bool = True,
    enable_links: bool = True,
    version: str = VERSION,
):
    out_dir.mkdir(parents=True, exist_ok=True)
    source_bytes = source.read_bytes()
    byte_count = len(source_bytes)
    # Moby's distributed dataset is ASCII; Latin-1 is a lossless fallback.
    try:
        txt = source_bytes.decode('utf-8-sig')
    except UnicodeDecodeError:
        txt = source_bytes.decode('latin-1')

    del source_bytes  # The decoded snapshot is now the sole input owner.

    source_records = 0
    internal_dups_removed = 0
    self_refs_removed = 0
    raw_by_head: dict[str, list[list[str]]] = collections.OrderedDict()
    heads_by_casefold: dict[str, list[str]] = collections.defaultdict(list)
    merged_exact_duplicates = []

    for number, record in enumerate(txt.splitlines(), 1):
        if not record.strip():
            continue
        raw = record.split(',')
        head = clean(raw[0])
        terms_raw = [term for value in raw[1:] if (term := clean(value))]
        if not head or not terms_raw:
            raise ValueError(
                f'Malformed record on input line {number}: expected headword,terms...'
            )
        source_records += 1

        # Deduplicate terms within this cluster (case-insensitively) and drop
        # exact self-references; keep case-distinct homograph refs (earth -> Earth).
        seen_cf: set[str] = set()
        terms: list[str] = []
        for term in terms_raw:
            if term == head:
                self_refs_removed += 1
                continue
            cf = term.casefold()
            if cf in seen_cf:
                internal_dups_removed += 1
                continue
            seen_cf.add(cf)
            terms.append(term)
        terms.sort(key=lambda t: (t.casefold(), t))

        if head in raw_by_head:
            merged_exact_duplicates.append(head)
            raw_by_head[head].append(terms)
        else:
            raw_by_head[head] = [terms]
            heads_by_casefold[head.casefold()].append(head)

    del txt  # No longer needed for cross-references or XML validation.

    if strict and source_records != EXPECTED_COUNT:
        raise ValueError(
            f'Unexpected {source_records:,} Moby records: expected {EXPECTED_COUNT:,}. '
            'The downloaded file may be incorrect.'
        )

    # Drop case-only self-references where no distinct homograph exists
    # (e.g. "foo" listing "Foo" when "Foo" is not a separate headword).
    for head, clusters in raw_by_head.items():
        homographs = set(heads_by_casefold[head.casefold()])
        if len(homographs) == 1:
            hcf = head.casefold()
            new_clusters = []
            for terms in clusters:
                filtered = []
                for term in terms:
                    if term.casefold() == hcf:
                        self_refs_removed += 1
                        continue
                    filtered.append(term)
                new_clusters.append(filtered)
            raw_by_head[head] = new_clusters

    # Assign stable sequential IDs after merging exact-case duplicates.
    exact_ids: dict[str, str] = {}
    lower_ids: dict[str, str] = {}
    for idx, head in enumerate(raw_by_head, 1):
        eid = f'moby_{idx:05d}'
        exact_ids[head] = eid
        cf = head.casefold()
        # Prefer the lowercase headword for ambiguous case-insensitive links.
        if cf not in lower_ids or (head.islower() and not head == cf.upper()):
            lower_ids[cf] = eid

    homograph_groups = [
        sorted(heads) for heads in heads_by_casefold.values() if len(heads) > 1
    ]

    total_associations = 0
    total_linked = 0
    max_associations = 0
    path = out_dir / 'Moby.xml'
    with path.open('w', encoding='utf-8', newline='\n') as f:
        f.write(XML_HEADER)
        for head, clusters in raw_by_head.items():
            eid = exact_ids[head]
            eh = html.escape(head, quote=True)
            entry_total = sum(len(c) for c in clusters)
            total_associations += entry_total
            max_associations = max(max_associations, entry_total)

            f.write(f'<d:entry id="{eid}" d:title="{eh}">')
            f.write(f'<d:index d:value="{eh}"/>')
            f.write(f'<h1>{eh}</h1>')

            cluster_chunks = []
            entry_linked = 0
            for c_idx, terms in enumerate(clusters, 1):
                markup, linked = render_cluster(
                    terms, eid, head, exact_ids, lower_ids, enable_links
                )
                entry_linked += linked
                if len(clusters) > 1:
                    cluster_chunks.append(
                        f'<p class="sense">Group {c_idx} · {len(terms):,} terms</p>{markup}'
                    )
                else:
                    cluster_chunks.append(markup)
            total_linked += entry_linked

            meta_bits = [f'{entry_total:,} related terms']
            if enable_links and entry_linked:
                meta_bits.append(f'{entry_linked:,} linked')
            if len(clusters) > 1:
                meta_bits.append(f'{len(clusters)} groups')
            f.write(f'<p class="meta">{" · ".join(meta_bits)}</p>')

            others = [h for h in heads_by_casefold[head.casefold()] if h != head]
            if others:
                links = ', '.join(
                    f'<a href="x-dictionary:r:{exact_ids[o]}">{html.escape(o)}</a>'
                    if enable_links
                    else html.escape(o)
                    for o in sorted(others)
                )
                f.write(f'<p class="seealso">Also see: {links}</p>')

            f.write(''.join(cluster_chunks))
            f.write(
                '<p class="note">Morad\'s Thesaurus · based on Moby Thesaurus II '
                '(public domain, Grady Ward) · broad related terms, not all synonyms.</p>'
            )
            f.write('</d:entry>\n')
        f.write(XML_FOOTER)

    meta = {
        'CFBundleDevelopmentRegion': 'English',
        'CFBundleIdentifier': 'org.moby-thesaurus.macos',
        'CFBundleName': "Morad's Thesaurus",
        'CFBundleDisplayName': "Morad's Thesaurus",
        'CFBundleShortVersionString': version,
        'DCSDictionaryCopyright': (
            "Morad's Thesaurus — based on Moby Thesaurus II (public domain, "
            'grant by Grady Ward, 2001). Compiled by Morad.'
        ),
        'DCSDictionaryManufacturerName': 'Morad (data by Grady Ward, public domain)',
        'DCSDictionaryUseSystemAppearance': True,
    }
    with (out_dir / 'Moby.plist').open('wb') as f:
        plistlib.dump(meta, f, fmt=plistlib.FMT_XML)
    (out_dir / 'Moby.css').write_text(CSS, encoding='utf-8')

    statistics = {
        'version': version,
        'source_records': source_records,
        'headwords': len(raw_by_head),
        'unique_casefold_headwords': len(heads_by_casefold),
        'merged_exact_duplicates': merged_exact_duplicates,
        'homograph_pairs': len(homograph_groups),
        'associations': total_associations,
        'linked_associations': total_linked,
        'internal_duplicates_removed': internal_dups_removed,
        'self_references_removed': self_refs_removed,
        'max_associations_for_one_headword': max_associations,
        'source_bytes': byte_count,
        'original_data': 'Moby Thesaurus II, Grady Ward',
        'links_enabled': enable_links,
    }
    (out_dir / 'source-statistics.json').write_text(
        json.dumps(statistics, indent=2) + '\n', encoding='utf-8'
    )

    # Parse to prove well-formed XML, even on non-macOS systems.
    count = count_xml_entries(path)
    if count != len(raw_by_head):
        raise ValueError(f'XML entry count {count} != headword count {len(raw_by_head)}')
    print(
        f'Generated {len(raw_by_head):,} Apple Dictionary entries '
        f'({source_records:,} source records); '
        f'{total_associations:,} associations ({total_linked:,} linked); '
        f'removed {internal_dups_removed:,} dup terms & {self_refs_removed:,} self-refs.'
    )
    if merged_exact_duplicates:
        print(
            f'Merged {len(merged_exact_duplicates)} exact-case duplicate headwords: '
            f'{merged_exact_duplicates}',
            file=sys.stderr,
        )
    return statistics


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path, help='Moby original mthesaur.txt')
    p.add_argument('--output', type=Path, default=Path('build/source'))
    p.add_argument('--version', default=VERSION)
    p.add_argument('--no-links', action='store_true', help='Disable clickable cross-references')
    p.add_argument(
        '--allow-fixture',
        action='store_true',
        help='For automated tests only: skip 30260-record validation',
    )
    args = p.parse_args()
    convert(
        args.source,
        args.output,
        strict=not args.allow_fixture,
        enable_links=not args.no_links,
        version=args.version,
    )


if __name__ == '__main__':
    main()
