"""Render a one-page, deterministic newspaper front page with vendored Pillow."""

from __future__ import annotations

import os
import sys
import tempfile
import zipfile
import ctypes
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def load_vendored_pillow():
    """Extract every wheel member, including pillow.libs beside PIL if present."""
    wheels = sorted((ROOT / "vendor").glob("[Pp]illow-*.whl"))
    if len(wheels) != 1:
        raise RuntimeError("Expected exactly one vendored Pillow wheel in vendor/.")
    extracted = tempfile.TemporaryDirectory(prefix="makefun-pillow-")
    with zipfile.ZipFile(wheels[0]) as wheel:
        wheel.extractall(extracted.name)
    lib_dir = Path(extracted.name) / "pillow.libs"
    load_order = lib_dir / "LOAD_ORDER"
    if load_order.is_file():
        for library in load_order.read_text(encoding="ascii").splitlines():
            ctypes.CDLL(str(lib_dir / library), mode=ctypes.RTLD_GLOBAL)
    sys.path.insert(0, extracted.name)
    return extracted


_PILLOW_TEMP = load_vendored_pillow()
from PIL import Image, ImageDraw, ImageFont  # noqa: E402


WIDTH = HEIGHT = 1024
MARGIN = 38
PAPER = "#f5f0e4"
INK = "#171714"
MUTED = "#635e55"
RED = "#a63025"
RULE = "#b8b09f"


LEADS = [
    {
        "section": "EUROPE",
        "headline": "EU Budget Summit Ends in Deadlock",
        "summary": 'EU leaders ended their budget summit without a deal. France\'s president called the proposed $223B of cuts to the long-term budget a "strategic mistake", and a €45B aid package for Ukraine was delayed.',
        "stat": "$223B OF CUTS DISPUTED",
        "icon": "parliament",
    },
    {
        "section": "UK · DEFENCE",
        "headline": "Britain Tells 100,000 Reservists to Prepare",
        "summary": "Britain told 100,000 military reservists to prepare for combat amid Russian threats — the first such call-up since the Cold War.",
        "stat": "100,000 CALLED UP",
        "icon": "shield",
    },
    {
        "section": "UKRAINE WAR",
        "headline": "Zelenskyy Slams US Missile Delays",
        "summary": "Ukraine's president voiced frustration at delays in US anti-ballistic missile deliveries and at the lack of pressure on Putin, as Kyiv tabled a Black Sea ceasefire offer.",
        "stat": "BLACK SEA CEASEFIRE OFFERED",
        "icon": "dove",
    },
    {
        "section": "US · WEATHER",
        "headline": "Winter Storm Snarls Thanksgiving Travel",
        "summary": "A winter storm disrupted more than 1,000 flights across the United States in the middle of the Thanksgiving travel rush.",
        "stat": "1,000+ FLIGHTS DISRUPTED",
        "icon": "snow",
    },
    {
        "section": "AFRICA · HEALTH",
        "headline": "Cheaper HIV Prevention Shot Reaches Africa",
        "summary": "The first global shipment of a cheaper HIV prevention shot arrived in Zambia, with Uganda next in line, as infection rates rise across the region.",
        "stat": "FIRST SHIPMENT IN ZAMBIA",
        "icon": "medical",
    },
    {
        "section": "KENYA · COURTS",
        "headline": "Cult Leader Guilty Over 123 Starvation Deaths",
        "summary": "A court in Mombasa found cult leader Paul Mackenzie guilty of the manslaughter of 123 followers, who were told to starve in order to meet Jesus.",
        "stat": "123 FOLLOWERS DEAD",
        "icon": "scales",
    },
    {
        "section": "INDONESIA · DISASTER",
        "headline": "Flooded Gold Mine Kills 13, 13 Still Missing",
        "summary": "Rescuers searched a flooded illegal gold mine for 13 miners still missing after floodwater killed 13 of their colleagues.",
        "stat": "13 DEAD · 13 MISSING",
        "icon": "flood",
    },
    {
        "section": "FRANCE · ECONOMY",
        "headline": "S&P Cuts France Outlook as Recession Bites",
        "summary": "S&P cut France's credit outlook to negative as the economy tipped into recession, with summer heat waves slowing Airbus factories.",
        "stat": "OUTLOOK CUT TO NEGATIVE",
        "icon": "down",
    },
    {
        "section": "MARKETS",
        "headline": "Tech Stocks Jump: Nasdaq's Best Week Since April",
        "summary": "Tech shares jumped as investors took a break from AI jitters; the Nasdaq finished its best week since April, and precious metals rallied.",
        "stat": "BEST WEEK SINCE APRIL",
        "icon": "market",
    },
    {
        "section": "SPORT · CHAMPIONS LEAGUE",
        "headline": "Real Madrid Rout PSV 5-1",
        "summary": "Real Madrid recovered from an early penalty to beat PSV 5-1 on Champions League Matchday 5; Manchester City drew 2-2 with Napoli.",
        "stat": "5-1 · MATCHDAY 5",
        "icon": "ball",
    },
]

NUMBERS = [
    ("100,000", "UK reservists told to prepare"),
    ("1,000+", "US flights disrupted by the storm"),
    ("13", "miners killed in Indonesia's mine flood"),
    ("123", "followers in the Kenya cult verdict"),
    ("$223B", "EU budget cuts disputed in Brussels"),
    ("12,000", "Congo Ebola cases passed"),
    ("3.025M", "people out of work in Germany"),
    ("5-1", "Real Madrid over PSV in Europe"),
]

BRIEFS = [
    ("MYANMAR", "Junta says it will not comply with UN court's genocide order."),
    ("LONDON", "A 24-hour Tube strike begins, snarling travel in the capital."),
    ("TARIFFS", "China, the EU and Brazil resist US tariffs of up to 20%."),
    ("OPENAI-APPLE", "OpenAI countersues Apple over alleged trade-secret theft."),
    ("CONGO", "Ebola cases pass 12,000 as fighting disrupts aid work."),
    ("CANADA", "Top court largely upholds Quebec's religious-symbols ban."),
    ("TAIWAN", "Voters choose mayors and local leaders across the island."),
    ("EU AUTOS", "Brussels caps Chinese hybrid-car imports from 1 December."),
    ("GERMANY", "Jobless numbers rise 9,000 to 3.025 million in November."),
    ("GAZA", "Hamas weighs its response as Israeli strikes escalate."),
]


def load_fonts():
    fonts = ROOT / "fonts"
    return {
        "masthead": ImageFont.truetype(str(fonts / "serif-bold.ttf"), 64),
        "headline": ImageFont.truetype(str(fonts / "serif-bold.ttf"), 19),
        "section": ImageFont.truetype(str(fonts / "sans-condensed-bold.ttf"), 13),
        "body": ImageFont.truetype(str(fonts / "sans-condensed.ttf"), 13),
        "stat": ImageFont.truetype(str(fonts / "sans-condensed-bold.ttf"), 12),
        "date": ImageFont.truetype(str(fonts / "sans-condensed.ttf"), 14),
        "numbers_title": ImageFont.truetype(str(fonts / "serif-bold.ttf"), 23),
        "number": ImageFont.truetype(str(fonts / "serif-bold.ttf"), 27),
        "caption": ImageFont.truetype(str(fonts / "sans-condensed.ttf"), 13),
        "brief_label": ImageFont.truetype(str(fonts / "sans-condensed-bold.ttf"), 13),
        "brief_text": ImageFont.truetype(str(fonts / "sans-condensed.ttf"), 13),
        "footer": ImageFont.truetype(str(fonts / "sans-condensed.ttf"), 13),
    }


def wrap(text, face, max_width, measure=None):
    """Word-wrap without dropping punctuation or changing supplied copy."""
    measure = measure or face.getlength
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = word if not current else current + " " + word
        if current and measure(candidate) > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


ICON_SCALE = 1.35
ICON_COLORS = {
    "parliament": "#8b4842",  # Deep red.
    "shield": "#466653",      # Forest green.
    "dove": "#536c81",        # Slate blue.
    "snow": "#536c81",
    "medical": "#8b4842",
    "scales": "#93733d",      # Ochre.
    "flood": "#536c81",
    "down": "#8b4842",
    "market": "#466653",
    "ball": "#93733d",
}


# Offsets from each story's right edge and section baseline. These keep the
# enlarged strokes clear of the existing text and rules without moving copy.
ICON_OFFSETS = {
    "parliament": (-42, -1),
    "shield": (-40, -2),
    "dove": (-44, -3),
    "snow": (-41, 0),
    "medical": (-46, -1),
    "scales": (-40, -3),
    "flood": (-42, -1),
    "down": (-36, -1),
    "market": (-37, -2),
    "ball": (-41, 0),
}


def draw_icon(draw, kind, x, y):
    """Enlarged line cuts, each in one muted editorial colour."""
    c = ICON_COLORS[kind]
    r = c
    w = 2

    def scaled(points):
        return [(x + round((px - x) * ICON_SCALE),
                 y + round((py - y) * ICON_SCALE)) for px, py in points]

    def line(points, fill=c, width=w):
        draw.line(scaled(points), fill=fill,
                  width=round(width * ICON_SCALE), joint="curve")

    def shape(kind, box, **kwargs):
        if "width" in kwargs:
            kwargs["width"] = round(kwargs["width"] * ICON_SCALE)
        getattr(draw, kind)(scaled([(box[0], box[1]), (box[2], box[3])]), **kwargs)

    if kind == "parliament":
        line([(x + 3, y + 9), (x + 16, y + 2), (x + 30, y + 9), (x + 3, y + 9)])
        for px in (7, 13, 20, 26):
            line([(x + px, y + 10), (x + px, y + 25)])
        line([(x + 3, y + 26), (x + 30, y + 26)], r)
        line([(x + 1, y + 29), (x + 32, y + 29)])
    elif kind == "shield":
        line([(x + 5, y + 3), (x + 28, y + 3), (x + 27, y + 18), (x + 17, y + 29), (x + 7, y + 18), (x + 5, y + 3)])
        line([(x + 12, y + 15), (x + 16, y + 19), (x + 23, y + 11)], r)
    elif kind == "dove":
        line([(x + 3, y + 17), (x + 10, y + 14), (x + 17, y + 6), (x + 21, y + 14), (x + 30, y + 10), (x + 25, y + 17), (x + 31, y + 20), (x + 20, y + 19), (x + 15, y + 25), (x + 12, y + 18), (x + 3, y + 17)])
        line([(x + 16, y + 16), (x + 20, y + 17)], r)
        line([(x + 2, y + 29), (x + 12, y + 27), (x + 22, y + 29), (x + 32, y + 27)])
    elif kind == "snow":
        line([(x + 15, y + 1), (x + 15, y + 29)])
        line([(x + 1, y + 15), (x + 29, y + 15)])
        line([(x + 4, y + 4), (x + 26, y + 26)])
        line([(x + 4, y + 26), (x + 26, y + 4)], r)
        for px, py, sx, sy in ((15, 1, -1, 1), (15, 1, 1, 1), (15, 29, -1, -1), (15, 29, 1, -1), (1, 15, 1, -1), (1, 15, 1, 1), (29, 15, -1, -1), (29, 15, -1, 1)):
            line([(x + px, y + py), (x + px + sx * 4, y + py + sy * 4)])
    elif kind == "medical":
        shape("ellipse", (x + 3, y + 2, x + 30, y + 29), outline=c, width=2)
        shape("rectangle", (x + 13, y + 7, x + 20, y + 24), fill=c)
        shape("rectangle", (x + 8, y + 12, x + 25, y + 19), fill=c)
    elif kind == "scales":
        line([(x + 16, y + 3), (x + 16, y + 27)])
        line([(x + 6, y + 28), (x + 26, y + 28)], r)
        line([(x + 6, y + 7), (x + 26, y + 7)])
        line([(x + 9, y + 7), (x + 4, y + 18), (x + 14, y + 18), (x + 9, y + 7)])
        line([(x + 23, y + 7), (x + 18, y + 18), (x + 28, y + 18), (x + 23, y + 7)])
        line([(x + 10, y + 25), (x + 22, y + 25)])
    elif kind == "flood":
        line([(x + 4, y + 20), (x + 10, y + 12), (x + 17, y + 19), (x + 23, y + 9), (x + 30, y + 19)])
        line([(x + 3, y + 23), (x + 10, y + 21), (x + 17, y + 23), (x + 24, y + 21), (x + 31, y + 23)], r)
        line([(x + 3, y + 28), (x + 10, y + 26), (x + 17, y + 28), (x + 24, y + 26), (x + 31, y + 28)])
    elif kind == "down":
        for i, h in enumerate((10, 15, 21, 25)):
            shape("rectangle", (x + 3 + i * 7, y + 28 - h, x + 8 + i * 7, y + 28), outline=c, width=1)
        line([(x + 4, y + 5), (x + 14, y + 11), (x + 21, y + 9), (x + 29, y + 18)], r)
        line([(x + 23, y + 17), (x + 29, y + 18), (x + 29, y + 12)], r)
    elif kind == "market":
        for i, h in enumerate((10, 16, 12, 23)):
            shape("rectangle", (x + 3 + i * 7, y + 28 - h, x + 8 + i * 7, y + 28), outline=c, width=1)
        line([(x + 3, y + 16), (x + 11, y + 14), (x + 18, y + 16), (x + 28, y + 5)], r)
        line([(x + 23, y + 5), (x + 28, y + 5), (x + 28, y + 10)], r)
    elif kind == "ball":
        shape("ellipse", (x + 2, y + 1, x + 30, y + 29), outline=c, width=2)
        draw.polygon(scaled([(x + 15, y + 8), (x + 21, y + 11), (x + 20, y + 18), (x + 13, y + 18), (x + 11, y + 12)]), outline=r)
        line([(x + 15, y + 8), (x + 14, y + 3)])
        line([(x + 21, y + 12), (x + 28, y + 10)])
        line([(x + 20, y + 18), (x + 24, y + 25)])
        line([(x + 13, y + 18), (x + 7, y + 24)])
        line([(x + 11, y + 12), (x + 4, y + 10)])


def draw_lead(draw, lead, x, y, width, faces):
    draw.text((x, y), lead["section"], fill=INK, font=faces["section"], anchor="lt")
    icon_dx, icon_dy = ICON_OFFSETS[lead["icon"]]
    draw_icon(draw, lead["icon"], x + width + icon_dx, y + icon_dy)

    head_y = y + 15
    head_lines = wrap(lead["headline"], faces["headline"], width - 2)
    head_step = 22
    for index, line in enumerate(head_lines):
        draw.text((x, head_y + index * head_step), line, fill=INK, font=faces["headline"], anchor="lt")

    body_y = head_y + len(head_lines) * head_step + 1
    body_lines = wrap(lead["summary"], faces["body"], width - 2)
    body_step = 15
    for index, line in enumerate(body_lines):
        draw.text((x, body_y + index * body_step), line, fill=INK, font=faces["body"], anchor="lt")

    stat_y = body_y + len(body_lines) * body_step + 1
    draw.text((x, stat_y), lead["stat"], fill=INK, font=faces["stat"], anchor="lt")
    return stat_y + 15 - y


def draw_brief(draw, lead, text, x, y, width, faces):
    draw.text((x, y), lead, fill=INK, font=faces["brief_label"], anchor="lt")
    item_lines = wrap(text, faces["brief_text"], width)
    if len(item_lines) != 1:
        raise ValueError(f"Brief {lead} does not fit on one item line.")
    step = 15
    for i, line in enumerate(item_lines):
        draw.text((x, y + (i + 1) * step), line, fill=INK, font=faces["brief_text"], anchor="lt")
    return (1 + len(item_lines)) * step


def build_image():
    image = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(image)
    faces = load_fonts()
    right = WIDTH - MARGIN
    content_width = right - MARGIN

    # The nameplate and edition line.
    draw.text((MARGIN, 18), "THE WORLD IN ONE IMAGE", font=faces["masthead"], fill=INK, anchor="lt")
    dateline = "Friday 27 November 2026"
    tagline = "All the world news that fits in one image"
    draw.text((MARGIN, 91), dateline, font=faces["date"], fill=INK, anchor="lt")
    tagline_width = faces["date"].getlength(tagline)
    draw.text((right - tagline_width, 91), tagline, font=faces["date"], fill=INK, anchor="lt")
    counts = "10 LEADS · 8 NUMBERS · 10 BRIEFS — FIVE CONTINENTS, ONE DAY."
    draw.text((MARGIN, 113), counts, font=faces["section"], fill=MUTED, anchor="lt")
    draw.line((MARGIN, 139, right, 139), fill=RED, width=3)

    # Lead stories sit in two balanced columns, with a small drawn mark on each.
    draw.text((MARGIN, 148), "TEN LEADS FROM FIVE CONTINENTS", fill=INK, font=faces["section"], anchor="lt")
    col_gap = 20
    col_width = (content_width - col_gap) // 2
    columns = (LEADS[:5], LEADS[5:])
    col_x = (MARGIN, MARGIN + col_width + col_gap)
    lead_y = 169
    draw.line((MARGIN, lead_y - 2, right, lead_y - 2), fill=RULE, width=1)

    for row in range(5):
        row_height = 0
        for col in range(2):
            used = draw_lead(draw, columns[col][row], col_x[col], lead_y, col_width - 7, faces)
            row_height = max(row_height, used)
        if row_height > 105:
            raise ValueError(f"Lead row {row + 1} needs {row_height}px; revise the layout rather than clipping copy.")
        lead_y += row_height + 7
        if row < 4:
            for col in range(2):
                draw.line((col_x[col], lead_y - 2, col_x[col] + col_width - 7, lead_y - 2), fill=RULE, width=1)
    draw.line((MARGIN + col_width + col_gap // 2, 167, MARGIN + col_width + col_gap // 2, lead_y - 7), fill=RULE, width=1)

    # Two tidy rows keep all eight figures legible at a glance.
    numbers_y = lead_y + 5
    draw.line((MARGIN, numbers_y, right, numbers_y), fill=INK, width=1)
    draw.text((MARGIN, numbers_y + 5), "THE DAY IN NUMBERS", font=faces["numbers_title"], fill=INK, anchor="lt")
    num_gap = 22
    num_width = (content_width - num_gap * 3) // 4
    nums_top = numbers_y + 34
    num_row_height = 48
    for index, (numeral, caption) in enumerate(NUMBERS):
        row, col = divmod(index, 4)
        x = MARGIN + col * (num_width + num_gap)
        y = nums_top + row * num_row_height
        if col:
            draw.line((x - num_gap // 2, y + 1, x - num_gap // 2, y + 42), fill=RULE, width=1)
        draw.text((x, y), numeral, font=faces["number"], fill=INK, anchor="lt")
        draw.text((x, y + 29), caption, font=faces["caption"], fill=MUTED, anchor="lt")
    numbers_end = nums_top + 2 * num_row_height

    # Three brief columns, with bold location/subject labels and wrapped lines.
    briefs_y = numbers_end + 4
    draw.line((MARGIN, briefs_y, right, briefs_y), fill=INK, width=1)
    draw.text((MARGIN, briefs_y + 4), "AROUND THE WORLD — 10 BRIEFS", font=faces["numbers_title"], fill=INK, anchor="lt")
    briefs_top = briefs_y + 30
    brief_gap = 21
    brief_width = (content_width - brief_gap * 2) // 3
    groups = (BRIEFS[0::3], BRIEFS[1::3], BRIEFS[2::3])
    brief_x = (MARGIN, MARGIN + brief_width + brief_gap, MARGIN + 2 * (brief_width + brief_gap))
    bottom = briefs_top
    for col, group in enumerate(groups):
        y = briefs_top
        for lead, item in group:
            height = draw_brief(draw, lead, item, brief_x[col], y, brief_width - 3, faces)
            y += height + 3
        bottom = max(bottom, y)

    # Both specified footer lines are measured before saving.
    footer_y = bottom + 3
    date_check = "DATE CHECK — Everything here happened, or was first reported, on Friday 27 November 2026; disputed claims are attributed to those who made them."
    sources = "Reporting: Dow Jones, BBC, Al Jazeera, Financial Times and agency reports of 27 November 2026."
    footer_font = faces["footer"]
    if footer_font.getlength(date_check) > content_width or footer_font.getlength(sources) > content_width:
        raise ValueError("Footer lines need wrapping at the selected body size.")
    draw.line((MARGIN, footer_y, right, footer_y), fill=INK, width=1)
    draw.text((MARGIN, footer_y + 5), date_check, font=footer_font, fill=INK, anchor="lt")
    draw.text((MARGIN, footer_y + 23), sources, font=footer_font, fill=INK, anchor="lt")
    if footer_y + 41 > HEIGHT - 12:
        raise ValueError(f"Content exceeds the page by {footer_y + 41 - (HEIGHT - 12)}px.")

    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out.mkdir(parents=True, exist_ok=True)
    image.save(out / "entry.png", format="PNG", optimize=True, compress_level=9)


if __name__ == "__main__":
    build_image()
