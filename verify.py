"""Verify the edition and optionally compare the sandbox copy."""

import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import re

from PIL import Image

from edition import DATE_CHECK, LEADS, ROOT, SHORTS, clock, load_edition


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def verify(path):
    edition, stories = load_edition()
    expected_ids = set(range(1, 34))
    require(set(stories) == expected_ids and edition['count'] == 33, 'Expected story IDs 1–33')
    require(set(LEADS).isdisjoint(SHORTS) and set(LEADS) | set(SHORTS) == expected_ids,
            'Every story must appear once as a lead or brief')
    require(len(LEADS) == 12, 'Expected 12 illustrated leads')
    counts = Counter(story['region'] for story in stories.values())
    require(counts == edition['region_counts'] and len(counts) == 7, 'Regional tally mismatch')

    times = [datetime.fromisoformat(story['published_utc']) for story in stories.values()]
    start = datetime(2026, 12, 5, 0, 1, tzinfo=timezone.utc)
    end = datetime(2026, 12, 5, 22, 55, tzinfo=timezone.utc)
    require(all(start <= time <= end for time in times) and min(times) == start and max(times) == end,
            'UTC window mismatch')

    supplement = (ROOT / 'data' / 'wabi-supplement.md').read_text(encoding='utf-8')
    blocks = re.split(r'^### (\d+)\. ', supplement, flags=re.MULTILINE)
    supplement_stories = dict(zip(map(int, blocks[1::2]), blocks[2::2]))
    require(set(supplement_stories) == expected_ids, 'Unexpected supplement story count')
    for story_id, story in stories.items():
        block = supplement_stories[story_id]
        require(block.splitlines()[0] == story['headline'] and story['source_url'] in block
                and f'/ 2026-12-05 {clock(story)} UTC' in block,
                f'Story {story_id} differs from the final supplement')

    png = path.read_bytes()
    require(len(png) <= 1_048_576, 'Entry exceeds the 1 MiB cap')
    with Image.open(path) as image:
        require(image.format == 'PNG' and image.size == (1024, 1024), 'Expected 1024 × 1024 PNG')
        page_copy = image.info.get('Front-page copy', '')
        image.verify()
    with Image.open(path) as image:
        image.load()

    require(not re.search(r'[\ufffd\u0080-\u009f]|Ã.|Â.|â[€€™œ]', page_copy),
            'Possible mojibake in rendered text')
    require(edition['weekday_title'] in page_copy and 'DATE CHECK\n' in page_copy
            and DATE_CHECK in page_copy, 'Missing edition date or DATE CHECK')
    flat_copy = ' '.join(page_copy.split())
    for headline in [lead[1] for lead in LEADS.values()] + list(SHORTS.values()):
        require(' '.join(headline.split()) in flat_copy, f'Missing printed headline: {headline}')

    print(f'{path}: 1024 × 1024 PNG, {len(png):,} bytes')
    print(f'SHA-256 {sha256(png).hexdigest()}')
    print('33 stories, 7 regions, 2026-12-05 00:01–22:55 UTC')
    print(f'DATE CHECK: {DATE_CHECK}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image', nargs='?', type=Path, default=ROOT / 'assets' / 'entry.png')
    verify(parser.parse_args().image)
