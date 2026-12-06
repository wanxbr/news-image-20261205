"""Lay out the edition and export a supersampled PNG with Pillow."""

from collections import Counter
from functools import lru_cache
from math import cos, pi

from PIL import Image, ImageDraw, ImageFont, PngImagePlugin

from artwork import coastlines, vignette
from edition import DATE_CHECK, HERO_DEK, LEADS, ROOT, SHORTS, STATUS_LABELS, clock, load_edition, source_label

SCALE = 3
PAPER = '#f7eedc'
INK = '#212c28'
MUTED = '#535b50'
RULE = '#b7a88f'
RED = '#982e28'
WHITE = '#fff4dc'
GREEN = '#2d584e'
MAP_BG = '#e7e9dc'

FONTS = {
    'display': 'InstrumentSerif-Regular.ttf', 'italic': 'InstrumentSerif-Italic.ttf',
    'serif': 'IBMPlexSerif-SemiBold.ttf', 'sans': 'Barlow-Medium.ttf', 'bold': 'Barlow-Bold.ttf',
}


@lru_cache(maxsize=None)
def font(face, size):
    return ImageFont.truetype(str(ROOT / 'assets' / 'fonts' / FONTS[face]),
                              round(size * SCALE), layout_engine=ImageFont.Layout.BASIC)


def px(values):
    return tuple(round(value * SCALE) for value in values)


class Page:
    def __init__(self):
        self.image = Image.new('RGB', (1024 * SCALE, 1024 * SCALE), PAPER)
        self.draw = ImageDraw.Draw(self.image)
        self.copy = []

    def rect(self, bounds, color):
        self.draw.rectangle(px(bounds), fill=color)

    def line(self, points, color=RULE, width=1):
        self.draw.line([px(point) for point in points], fill=color, width=max(1, round(width * SCALE)))

    def poly(self, points, color):
        self.draw.polygon([px(point) for point in points], fill=color)

    def disk(self, x, y, r, fill, outline=None):
        self.draw.ellipse(px((x-r, y-r, x+r, y+r)), fill=fill, outline=outline, width=SCALE)

    def width(self, text, face, size):
        return self.draw.textlength(text, font=font(face, size)) / SCALE

    def text(self, x, y, text, face, size, color=INK, align='l', width=None):
        text_width = self.width(text, face, size)
        if width is not None and text_width > width:
            raise ValueError(f'{text!r} is {text_width:.1f} px in a {width} px slot')
        self.copy.append(text)
        self.draw.text(px((x, y)), text, font=font(face, size), fill=color, anchor=align+'s')

    def wrap(self, text, face, size, width):
        lines = []
        line = ''
        for word in text.split():
            candidate = f'{line} {word}'.strip()
            if line and self.width(candidate, face, size) > width:
                lines.append(line)
                line = word
            else:
                line = candidate
        if line:
            lines.append(line)
        return lines

    def export(self):
        metadata = PngImagePlugin.PngInfo()
        metadata.add_itxt('Front-page copy', '\n'.join(self.copy))
        image = self.image.resize((1024, 1024), Image.Resampling.LANCZOS)
        image.save(ROOT / 'assets' / 'entry.png', pnginfo=metadata, optimize=True)


def timestamp_minutes(story):
    hours, minutes = map(int, clock(story).split(':'))
    return 60 * hours + minutes


def masthead(page, edition, stories):
    page.rect((0, 0, 1024, 9), GREEN)
    page.text(32, 32, 'W O R L D   N E W S', 'bold', 13, RED)
    page.text(992, 32, edition['weekday_title'], 'bold', 17, align='r')
    page.text(30, 102, 'The World', 'display', 80)
    page.text(343, 102, 'in a Day', 'italic', 80, GREEN)
    page.line([(32, 119), (992, 119)], INK, 2)
    page.line([(680, 47), (680, 105)], RULE)
    page.text(702, 68, f'{len(stories)} stories · {len(edition["region_counts"])} regions', 'serif', 24)
    page.text(703, 93, 'THIS DAY ONLY  /  FIRST PUBLICATIONS', 'bold', 12, RED)

    page.text(32, 149, 'UTC TIMELINE', 'bold', 14)
    page.text(32, 164, 'One tick per story', 'sans', 11, MUTED)
    x0, x1 = 178, 974

    def timeline_x(minute):
        return x0 + (x1 - x0) * minute / 1440

    page.rect((timeline_x(1375), 131, x1, 152), '#edd6c5')
    page.line([(x0, 150), (x1, 150)], RULE)
    collisions = Counter()
    for story in stories.values():
        minute = timestamp_minutes(story)
        x = timeline_x(minute)
        bucket = round(x / 4)
        y = 149 - 5 * collisions[bucket]
        page.line([(x, y - 4), (x, y)], RED if story['id'] in LEADS else GREEN, 1.4)
        collisions[bucket] += 1
    for hour in (0, 6, 12, 18, 24):
        x = timeline_x(60 * hour)
        page.line([(x, 150), (x, 154)], INK)
        page.text(x, 167, f'{hour:02}:00', 'bold', 10, MUTED, 'm')


def story_credit(page, x, y, story, width):
    status = STATUS_LABELS.get(story['id'], story['status'])
    color = GREEN if status in ('OFFICIAL', 'CONFIRMED') else RED
    tag_width = page.width(status, 'bold', 9.5) + 10
    page.rect((x, y-10, x+tag_width, y+3), color)
    page.text(x+5, y, status, 'bold', 9.5, WHITE)
    page.text(x+tag_width+6, y, f'{source_label(story)}  ·  {clock(story)}', 'bold', 11,
              MUTED, width=width-tag_width-6)


def lead_feature(page, story):
    x, y = 32, 181
    page.rect((x, y, 485, 391), '#eedfc5')
    page.line([(x, y), (485, y)], RED, 3)
    page.text(47, 205, '01  /  LATIN AMERICA  /  TRADE', 'bold', 13, RED)
    vignette(page, 'trade', 345, 211, 122, GREEN, RED, '#f6ebd3')
    for offset, line in enumerate(LEADS[1][1].splitlines()):
        page.text(46, 253 + 43 * offset, line, 'display', 42, width=299)
    for offset, line in enumerate(page.wrap(HERO_DEK, 'sans', 15.5, 420)):
        page.text(47, 330 + 18 * offset, line, 'sans', 15.5, width=420)
    story_credit(page, 47, 374, story, 420)


# Callout offsets keep adjacent news locations distinct on the schematic map.
PIN_OFFSETS = {
    1: (2, 12), 3: (-7, -9), 4: (-2, -12), 6: (8, -4),
    8: (-11, 7), 10: (4, 16), 11: (21, 3), 17: (-6, -9),
    23: (14, -13), 27: (-3, 14), 28: (-13, 9), 31: (6, 11),
}


def world_map(page, stories):
    left, right = 497, 992
    page.rect((left, 181, right, 391), MAP_BG)
    page.line([(left, 181), (right, 181)], GREEN, 3)
    page.text(left+14, 205, 'LEAD STORY LOCATIONS', 'bold', 13, GREEN)
    page.text(right-14, 205, '12 NUMBERED STORIES', 'bold', 11, MUTED, 'r')

    def project(lon, lat):
        scale = 0.72 + 0.28 * cos(lat * pi / 180)
        return 744.5 + lon * scale * 1.27, 299 - lat * 1.02

    for lat in (-45, -15, 15, 45, 75):
        page.line([project(lon, lat) for lon in range(-180, 181, 5)], '#c7d0c4', 0.65)
    for lon in range(-150, 151, 30):
        page.line([project(lon, lat) for lat in range(-55, 81, 5)], '#c7d0c4', 0.65)
    for coast in coastlines():
        points = [project(*pair) for pair in coast]
        page.poly(points, '#a3b5a6')
        page.line(points + [points[0]], '#708e80', 0.7)

    # Washington is a representative location for the nationwide FBI alert.
    for story_id, (dx, dy) in PIN_OFFSETS.items():
        story = stories[story_id]
        x, y = project(story['lon'], story['lat'])
        page.line([(x, y), (x+dx, y+dy)], INK, 1)
        page.disk(x, y, 1.7, INK)
    for story_id, (dx, dy) in PIN_OFFSETS.items():
        story = stories[story_id]
        x, y = project(story['lon'], story['lat'])
        page.disk(x+dx, y+dy, 8, RED, WHITE)
        page.text(x+dx, y+dy+3.2, f'{story_id:02}', 'bold', 9, WHITE, 'm')


def lead_grid(page, stories):
    lead_ids = [story_id for story_id in LEADS if story_id != 1]
    for index, story_id in enumerate(lead_ids):
        row, column = divmod(index, 4)
        x, y = 32 + 242 * column, 402 + 101 * row
        section, headline, illustration = LEADS[story_id]
        page.line([(x, y), (x+234, y)], RULE)
        page.disk(x+8, y+13, 8, RED)
        page.text(x+8, y+16, f'{story_id:02}', 'bold', 10, WHITE, 'm')
        page.text(x+21, y+17, section, 'bold', 10.5, GREEN)
        page.rect((x+179, y+25, x+233, y+76), ('#eadbc5', '#e3e9db', '#eee0ca')[row])
        vignette(page, illustration, x+182, y+27, 48, GREEN, '#a4543d', WHITE)
        for offset, line in enumerate(headline.splitlines()):
            page.text(x, y+39+17*offset, line, 'serif', 16.5, width=176)
        story_credit(page, x, y+88, stories[story_id], 233)

    x, y = 758, 604
    page.rect((x, y, 992, y+94), GREEN)
    page.text(x+13, y+19, 'THE REGIONAL TALLY', 'bold', 11, WHITE)
    counts = Counter(story['region'] for story in stories.values())
    for index, region in enumerate(sorted(counts)):
        column, row = divmod(index, 4)
        left = x+13 + 110*column
        baseline = y+37 + 15*row
        page.text(left, baseline, str(counts[region]), 'bold', 13, '#f0c097')
        page.text(left+14, baseline, region, 'sans', 12, WHITE)


def shorts_section(page, stories):
    page.line([(32, 708), (992, 708)], INK, 2)
    page.text(31, 739, 'Also on this day', 'display', 35)
    page.text(992, 736, '21 BRIEFS  /  FIRST PUBLISHED IN UTC', 'bold', 12, RED, 'r')
    page.line([(32, 747), (992, 747)], RULE)
    for index, story_id in enumerate(SHORTS):
        column, row = divmod(index, 7)
        x, y = 32 + 324 * column, 751 + row * 31
        story = stories[story_id]
        page.text(x, y+10, clock(story), 'bold', 11, RED)
        lines = page.wrap(SHORTS[story_id], 'bold', 12, 269)
        if len(lines) > 2:
            raise ValueError(f'Brief {story_id} exceeds two lines')
        for offset, line in enumerate(lines):
            page.text(x+37, y+10+11*offset, line, 'bold', 12, width=269)
        page.text(x+37, y+(28 if len(lines) == 2 else 23), source_label(story), 'sans', 9, MUTED)
        if row < 6:
            page.line([(x, y+30), (x+312, y+30)], RULE, 0.55)
    for x in (350, 674):
        page.line([(x, 750), (x, 966)], RULE, 0.65)


def render():
    edition, stories = load_edition()
    page = Page()
    masthead(page, edition, stories)
    lead_feature(page, stories[1])
    world_map(page, stories)
    lead_grid(page, stories)
    shorts_section(page, stories)
    page.rect((32, 974, 992, 1012), RED)
    page.text(45, 998, 'DATE CHECK', 'bold', 14, WHITE)
    page.line([(143, 981), (143, 1005)], '#d59078')
    for offset, line in enumerate(DATE_CHECK.splitlines()):
        page.text(156, 989 + 15 * offset, line, 'bold', 14, WHITE, width=820)
    page.export()


if __name__ == '__main__':
    render()
