"""Render a deterministic illustrated one-page newspaper with vendored Pillow."""

from __future__ import annotations

import ctypes
import os
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load_vendored_pillow():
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
SLATE = "#536c81"
FOREST = "#466653"
OCHRE = "#93733d"
RULE = "#b8b09f"
PALE_BLUE = "#e6eceb"
PALE_RED = "#efe0d8"

LEADS = [
    {"section": "EUROPE", "headline": "EU Budget Summit Ends in Deadlock", "summary": 'EU leaders ended their budget summit without a deal. France\'s president called the proposed $223B of cuts to the long-term budget a "strategic mistake", and a €45B aid package for Ukraine was delayed.', "stat": "$223B OF CUTS DISPUTED", "scene": "eu"},
    {"section": "UK · DEFENCE", "headline": "Britain Tells 100,000 Reservists to Prepare", "summary": "Britain told 100,000 military reservists to prepare for combat amid Russian threats — the first such call-up since the Cold War.", "stat": "100,000 CALLED UP", "scene": "uk"},
    {"section": "UKRAINE WAR", "headline": "Zelenskyy Slams US Missile Delays", "summary": "Ukraine's president voiced frustration at delays in US anti-ballistic missile deliveries and at the lack of pressure on Putin, as Kyiv tabled a Black Sea ceasefire offer.", "stat": "BLACK SEA CEASEFIRE OFFERED", "scene": "ukraine"},
    {"section": "US · WEATHER", "headline": "Winter Storm Snarls Thanksgiving Travel", "summary": "A winter storm disrupted more than 1,000 flights across the United States in the middle of the Thanksgiving travel rush.", "stat": "1,000+ FLIGHTS DISRUPTED", "scene": "storm"},
    {"section": "AFRICA · HEALTH", "headline": "Cheaper HIV Prevention Shot Reaches Africa", "summary": "The first global shipment of a cheaper HIV prevention shot arrived in Zambia, with Uganda next in line, as infection rates rise across the region.", "stat": "FIRST SHIPMENT IN ZAMBIA", "scene": "hiv"},
    {"section": "KENYA · COURTS", "headline": "Cult Leader Guilty Over 123 Starvation Deaths", "summary": "A court in Mombasa found cult leader Paul Mackenzie guilty of the manslaughter of 123 followers, who were told to starve in order to meet Jesus.", "stat": "123 FOLLOWERS DEAD", "scene": "kenya"},
    {"section": "INDONESIA · DISASTER", "headline": "Flooded Gold Mine Kills 13, 13 Still Missing", "summary": "Rescuers searched a flooded illegal gold mine for 13 miners still missing after floodwater killed 13 of their colleagues.", "stat": "13 DEAD · 13 MISSING", "scene": "mine"},
    {"section": "FRANCE · ECONOMY", "headline": "S&P Cuts France Outlook as Recession Bites", "summary": "S&P cut France's credit outlook to negative as the economy tipped into recession, with summer heat waves slowing Airbus factories.", "stat": "OUTLOOK CUT TO NEGATIVE", "scene": "france"},
    {"section": "MARKETS", "headline": "Tech Stocks Jump: Nasdaq's Best Week Since April", "summary": "Tech shares jumped as investors took a break from AI jitters; the Nasdaq finished its best week since April, and precious metals rallied.", "stat": "BEST WEEK SINCE APRIL", "scene": "nasdaq"},
    {"section": "SPORT · CHAMPIONS LEAGUE", "headline": "Real Madrid Rout PSV 5-1", "summary": "Real Madrid recovered from an early penalty to beat PSV 5-1 on Champions League Matchday 5; Manchester City drew 2-2 with Napoli.", "stat": "5-1 · MATCHDAY 5", "scene": "madrid"},
]

NUMBERS = [
    ("100,000", "UK reservists told to prepare"), ("1,000+", "US flights disrupted by the storm"),
    ("13", "miners killed in Indonesia's mine flood"), ("123", "followers in the Kenya cult verdict"),
    ("$223B", "EU budget cuts disputed in Brussels"), ("12,000", "Congo Ebola cases passed"),
    ("3.025M", "people out of work in Germany"), ("5-1", "Real Madrid over PSV in Europe"),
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
    ("UKRAINE", "Russia fires 155 drones overnight; 110 are downed, one man is killed in Zaporizhzhia."),
    ("SAUDI ARABIA", "A Houthi strike on the Jazan oil refinery kills a Nepali worker; coalition jets hit Sanaa."),
    ("HORMUZ", "Iran says two oil tankers struck naval mines in the Strait of Hormuz."),
    ("BRITAIN", "Net migration falls to 77,000, the lowest since 1997."),
    ("NEW ZEALAND", "The final election count deadlocks parliament: the coalition holds 65 of 130 seats."),
    ("EGYPT", "A fuel-tanker inferno on a highway near Cairo kills 29 people and wounds 20."),
    ("US AIR FORCE", "Hackers breach the Air Force's Cloud One platform."),
    ("CHINA", "Stocks surge after the cabinet pledges stronger support for the market."),
    ("PAKISTAN", "The Karachi building-collapse toll rises to seven, with 14 people still missing."),
    ("KOREA", "Seoul repatriates six North Koreans found in a drifting fishing boat."),
]


def load_fonts():
    fonts = ROOT / "fonts"
    return {
        "masthead": ImageFont.truetype(str(fonts / "serif-bold.ttf"), 64),
        "headline": ImageFont.truetype(str(fonts / "serif-bold.ttf"), 16),
        "section": ImageFont.truetype(str(fonts / "sans-condensed-bold.ttf"), 10),
        "body": ImageFont.truetype(str(fonts / "sans-condensed.ttf"), 10),
        "stat": ImageFont.truetype(str(fonts / "sans-condensed-bold.ttf"), 10),
        "date": ImageFont.truetype(str(fonts / "sans-condensed.ttf"), 14),
        "numbers_title": ImageFont.truetype(str(fonts / "serif-bold.ttf"), 20),
        "number": ImageFont.truetype(str(fonts / "serif-bold.ttf"), 23),
        "caption": ImageFont.truetype(str(fonts / "sans-condensed.ttf"), 9),
        "brief_label": ImageFont.truetype(str(fonts / "sans-condensed-bold.ttf"), 11),
        "brief_text": ImageFont.truetype(str(fonts / "sans-condensed.ttf"), 11),
        "footer": ImageFont.truetype(str(fonts / "sans-condensed.ttf"), 12),
    }


def wrap(text, face, max_width):
    lines, current = [], ""
    for word in text.split():
        candidate = word if not current else current + " " + word
        if current and face.getlength(candidate) > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def poly(draw, pts, fill, outline=None):
    draw.polygon(pts, fill=fill)
    if outline:
        draw.line(pts + [pts[0]], fill=outline, width=1, joint="curve")


def scene(draw, kind, x, y, w=118, h=64):
    """Small flat illustrations: each has a bounded panel and no lettering."""
    bg = {"eu": "#e8ddd0", "uk": "#dce7df", "ukraine": "#d9e0e9", "storm": "#dbe5eb", "hiv": "#eadfd1", "kenya": "#e9dfc8", "mine": "#d6e2e3", "france": "#eadbd7", "nasdaq": "#dae6dc", "madrid": "#e8dfc9"}[kind]
    draw.rectangle((x, y, x + w, y + h), fill=bg, outline=INK, width=1)
    if kind == "eu":
        draw.rectangle((x+24,y+28,x+87,y+54), fill="#9b5549")
        draw.polygon([(x+18,y+28),(x+93,y+28),(x+55,y+12)], fill="#b8784e")
        for px in (x+33,x+46,x+59,x+72): draw.rectangle((px,y+33,px+6,y+54), fill="#efe7d5")
        draw.rectangle((x+8,y+17,x+11,y+44), fill=SLATE); draw.polygon([(x+5,y+17),(x+14,y+17),(x+10,y+9)], fill=SLATE)
        draw.rectangle((x+101,y+16,x+104,y+44), fill=RED); draw.polygon([(x+98,y+16),(x+107,y+16),(x+102,y+9)], fill=RED)
        draw.line((x+11,y+43,x+37,y+50), fill=SLATE, width=2); draw.line((x+101,y+43,x+79,y+50), fill=RED, width=2)
    elif kind == "uk":
        poly(draw, [(x+10,y+11),(x+108,y+11),(x+100,y+55),(x+18,y+55)], "#719078", INK)
        poly(draw, [(x+59,y+15),(x+91,y+15),(x+99,y+53),(x+20,y+53),(x+27,y+15)], "#f0e6cd")
        for px in (x+30,x+46,x+62,x+78):
            draw.ellipse((px,y+28,px+8,y+36), fill=SLATE); draw.rectangle((px+2,y+35,px+6,y+51), fill=SLATE)
        poly(draw, [(x+43,y+14),(x+59,y+5),(x+75,y+14),(x+72,y+35),(x+59,y+47),(x+46,y+35)], "#a8c5b0", INK)
    elif kind == "ukraine":
        draw.rectangle((x+1,y+40,x+w-1,y+h-1), fill="#69788b")
        for px,ph in ((x+9,16),(x+25,27),(x+44,19),(x+60,33),(x+81,22),(x+98,29)):
            draw.rectangle((px,y+40-ph,px+13,y+40), fill="#354755")
            draw.rectangle((px+4,y+44-ph,px+6,y+47-ph), fill=OCHRE)
        draw.line((x+18,y+16,x+81,y+38), fill="#ece3bc", width=4); draw.line((x+20,y+14,x+84,y+35), fill=RED, width=2)
        poly(draw, [(x+80,y+37),(x+91,y+34),(x+84,y+42)], RED)
    elif kind == "storm":
        draw.rectangle((x+1,y+44,x+w-1,y+h-1), fill="#c4d1d3")
        poly(draw, [(x+24,y+43),(x+24,y+27),(x+54,y+14),(x+84,y+27),(x+84,y+43)], "#d8c8ac", INK)
        draw.rectangle((x+48,y+32,x+61,y+43), fill="#6b7780")
        poly(draw, [(x+69,y+22),(x+88,y+18),(x+104,y+22),(x+88,y+26)], SLATE)
        draw.ellipse((x+83,y+19,x+87,y+23), fill=SLATE)
        for px,py in ((10,12),(35,8),(101,10),(15,31),(95,35),(69,8),(112,28)):
            draw.line((x+px,y+py,x+px-3,y+py+7), fill="#f7f8f2", width=2)
    elif kind == "hiv":
        poly(draw, [(x+11,y+28),(x+26,y+16),(x+43,y+19),(x+54,y+29),(x+45,y+42),(x+25,y+45)], "#c49c6b", INK)
        draw.rounded_rectangle((x+65,y+18,x+85,y+43), radius=3, fill="#f1e5c9", outline=RED, width=1)
        draw.rectangle((x+69,y+21,x+81,y+28), fill=RED)
        draw.line((x+86,y+27,x+106,y+17), fill=INK, width=2); draw.line((x+103,y+16,x+109,y+16), fill=INK, width=1)
        draw.line((x+68,y+45,x+95,y+45), fill=SLATE, width=2)
    elif kind == "kenya":
        draw.rectangle((x+1,y+38,x+w-1,y+h-1), fill="#88704d")
        for px in (x+9,x+23,x+38,x+52,x+67,x+82,x+96): draw.ellipse((px,y+31,px+10,y+43), fill="#38434a")
        draw.line((x+59,y+11,x+59,y+47), fill=INK, width=2); draw.line((x+38,y+20,x+80,y+20), fill=INK, width=2)
        draw.ellipse((x+28,y+20,x+47,y+26), fill=OCHRE, outline=INK); draw.ellipse((x+71,y+20,x+90,y+26), fill=OCHRE, outline=INK)
        draw.line((x+58,y+12,x+58,y+6), fill=INK, width=2); draw.rectangle((x+49,y+47,x+69,y+51), fill=INK)
    elif kind == "mine":
        draw.rectangle((x+1,y+43,x+w-1,y+h-1), fill="#75989a")
        poly(draw, [(x+18,y+44),(x+25,y+24),(x+43,y+13),(x+67,y+20),(x+77,y+44)], "#4b5456", INK)
        draw.ellipse((x+36,y+27,x+65,y+53), fill="#1d2c31")
        for px in (x+30,x+78):
            draw.line((px,y+26,px,y+47), fill=OCHRE, width=2); draw.ellipse((px-3,y+23,px+3,y+29), fill="#f4d26d")
        draw.line((x+4,y+50,x+31,y+48), fill="#dbe9e4", width=2); draw.line((x+78,y+50,x+110,y+47), fill="#dbe9e4", width=2)
    elif kind == "france":
        draw.rectangle((x+1,y+45,x+w-1,y+h-1), fill="#b6a99c")
        for px,ph in ((x+9,16),(x+28,24),(x+49,12),(x+68,28),(x+91,19)): draw.rectangle((px,y+45-ph,px+15,y+45), fill="#d6c6b6")
        draw.line((x+5,y+13,x+34,y+19,x+58,y+16,x+82,y+31,x+108,y+40), fill=RED, width=3)
        poly(draw, [(x+103,y+35),(x+110,y+40),(x+101,y+42)], RED)
    elif kind == "nasdaq":
        draw.rectangle((x+1,y+43,x+w-1,y+h-1), fill="#81958b")
        for px,ph in ((x+9,22),(x+24,31),(x+42,17),(x+58,37),(x+77,25),(x+95,43)): draw.rectangle((px,y+43-ph,px+12,y+43), fill="#536c81")
        draw.line((x+5,y+38,x+28,y+31,x+48,y+35,x+70,y+21,x+108,y+8), fill=FOREST, width=3)
        poly(draw, [(x+101,y+8),(x+109,y+8),(x+107,y+16)], FOREST)
    elif kind == "madrid":
        draw.rectangle((x+1,y+43,x+w-1,y+h-1), fill="#3e4d58")
        draw.rectangle((x+14,y+34,x+104,y+48), fill="#b25a3d")
        for px in (x+23,x+43,x+63,x+83,x+99): draw.rectangle((px,y+25,px+3,y+42), fill="#f2d783")
        draw.ellipse((x+51,y+30,x+63,y+42), fill="#f5ebcf", outline=INK)
        draw.line((x+57,y+36,x+74,y+26), fill="#f5ebcf", width=2)
        draw.ellipse((x+55,y+5,x+61,y+11), fill="#f7dc79"); draw.line((x+58,y+11,x+58,y+25), fill="#f7dc79", width=2)


def draw_lead(draw, lead, x, y, width, faces, boxes):
    scene_w, scene_h = 118, 64
    scene(draw, lead["scene"], x, y + 1, scene_w, scene_h)
    boxes.append((x, y + 1, x + scene_w, y + 1 + scene_h, "scene"))
    tx = x + scene_w + 10
    tw = width - scene_w - 10
    draw.text((tx, y), lead["section"], fill=MUTED, font=faces["section"], anchor="lt")
    headlines = wrap(lead["headline"], faces["headline"], tw)
    hy = y + 11
    for i, line in enumerate(headlines): draw.text((tx, hy + i * 17), line, fill=INK, font=faces["headline"], anchor="lt")
    by = hy + len(headlines) * 17 + 1
    body = wrap(lead["summary"], faces["body"], tw)
    for i, line in enumerate(body): draw.text((tx, by + i * 12), line, fill=INK, font=faces["body"], anchor="lt")
    sy = by + len(body) * 12 + 1
    draw.text((tx, sy), lead["stat"], fill=RED, font=faces["stat"], anchor="lt")
    boxes.append((tx, y, tx + tw, sy + 12, "lead text"))
    return max(scene_h + 2, sy + 12 - y)


def draw_brief(draw, tag, text, x, y, width, faces, boxes):
    draw.text((x, y), tag, fill=RED if len(tag) > 8 else FOREST, font=faces["brief_label"], anchor="lt")
    lines = wrap(text, faces["brief_text"], width)
    for i, line in enumerate(lines): draw.text((x, y + 12 + i * 12), line, fill=INK, font=faces["brief_text"], anchor="lt")
    boxes.append((x, y, x + width, y + 12 + len(lines) * 12, "brief"))
    return 12 + len(lines) * 12


def draw_map(draw, x, y, w, h):
    draw.rectangle((x, y, x+w, y+h), fill=PALE_BLUE, outline=SLATE, width=1)
    # Blocky continents, intentionally legible at thumbnail scale.
    land = "#9caf9e"
    poly(draw, [(x+18,y+28),(x+48,y+16),(x+79,y+19),(x+102,y+34),(x+89,y+47),(x+63,y+43),(x+48,y+58),(x+27,y+51)], land)
    poly(draw, [(x+93,y+63),(x+114,y+69),(x+122,y+94),(x+113,y+124),(x+99,y+106),(x+103,y+83)], land)
    poly(draw, [(x+132,y+23),(x+166,y+17),(x+198,y+27),(x+218,y+43),(x+206,y+57),(x+174,y+53),(x+153,y+45),(x+136,y+50),(x+123,y+37)], land)
    poly(draw, [(x+181,y+60),(x+202,y+63),(x+216,y+78),(x+207,y+105),(x+184,y+119),(x+166,y+100),(x+171,y+77)], land)
    poly(draw, [(x+223,y+27),(x+247,y+22),(x+273,y+33),(x+280,y+51),(x+262,y+62),(x+238,y+54),(x+224,y+43)], land)
    poly(draw, [(x+258,y+77),(x+282,y+87),(x+288,y+108),(x+274,y+125),(x+250,y+114),(x+244,y+93)], land)
    # Pins for lead cities and the brief locations.
    pins = [
        (182,35,RED),(185,42,RED),(199,48,RED),(52,37,RED),(40,42,RED),(102,85,RED),(261,43,RED),(158,36,RED),(236,37,RED),(224,91,RED),
        (194,34,FOREST),(181,40,FOREST),(210,43,FOREST),(116,89,FOREST),(273,43,FOREST),(255,54,FOREST),(266,99,FOREST),(246,102,FOREST),(236,45,FOREST),(201,29,FOREST),
    ]
    for px, py, c in pins:
        draw.ellipse((x+px-2,y+py-2,x+px+2,y+py+2), fill=c, outline=INK)
    draw.text((x+8,y+h-15), "RED = LEADS   GREEN = BRIEFS", fill=INK, font=ImageFont.truetype(str(ROOT / "fonts" / "sans-condensed.ttf"), 9), anchor="lt")


def build_image():
    image = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(image)
    faces = load_fonts()
    right = WIDTH - MARGIN
    content_width = right - MARGIN
    boxes = []

    draw.text((MARGIN, 18), "THE WORLD IN ONE IMAGE", font=faces["masthead"], fill=INK, anchor="lt")
    dateline = "Friday 27 November 2026"
    tagline = "All the world news that fits in one image"
    draw.text((MARGIN, 91), dateline, font=faces["date"], fill=INK, anchor="lt")
    draw.text((right - faces["date"].getlength(tagline), 91), tagline, font=faces["date"], fill=INK, anchor="lt")
    counts = "10 LEADS · 8 NUMBERS · 20 BRIEFS — 38 STORIES, FIVE CONTINENTS, ONE DAY."
    draw.text((MARGIN, 113), counts, font=faces["section"], fill=MUTED, anchor="lt")
    draw.line((MARGIN, 133, right, 133), fill=RED, width=3)

    # A compact colour band keeps all eight figures near the top.
    band_y, band_h = 141, 83
    draw.rectangle((MARGIN, band_y, right, band_y + band_h), fill="#eee8dc")
    draw.text((MARGIN + 9, band_y + 5), "THE DAY IN NUMBERS", font=faces["numbers_title"], fill=INK, anchor="lt")
    num_top = band_y + 33
    num_gap = 15
    num_w = (content_width - 3 * num_gap) // 4
    number_colours = (RED, SLATE, FOREST, OCHRE)
    for i, (numeral, caption) in enumerate(NUMBERS):
        row, col = divmod(i, 4)
        nx = MARGIN + col * (num_w + num_gap)
        ny = num_top + row * 25
        if row == 1: draw.line((nx, ny - 3, nx + num_w, ny - 3), fill=RULE, width=1)
        draw.text((nx, ny), numeral, font=faces["number"], fill=number_colours[col], anchor="lt")
        draw.text((nx + max(66, faces["number"].getlength(numeral) + 5), ny + 4), caption, font=faces["caption"], fill=MUTED, anchor="lt")

    leads_y = 232
    draw.text((MARGIN, leads_y), "TEN LEADS FROM FIVE CONTINENTS", fill=INK, font=faces["section"], anchor="lt")
    lead_start = leads_y + 14
    gap = 20
    col_w = (content_width - gap) // 2
    xs = (MARGIN, MARGIN + col_w + gap)
    draw.line((MARGIN, lead_start - 3, right, lead_start - 3), fill=RULE, width=1)
    for row in range(5):
        top = lead_start + row * 84
        for col in range(2):
            draw_lead(draw, LEADS[col * 5 + row], xs[col], top, col_w, faces, boxes)
        if row < 4: draw.line((MARGIN, top + 82, right, top + 82), fill=RULE, width=1)
    draw.line((MARGIN + col_w + gap // 2, lead_start, MARGIN + col_w + gap // 2, lead_start + 5 * 84 - 2), fill=RULE, width=1)

    lower_y = lead_start + 5 * 84 + 3
    draw.line((MARGIN, lower_y, right, lower_y), fill=INK, width=1)
    map_x, map_y, map_w, map_h = MARGIN, lower_y + 5, 310, 157
    draw.text((map_x, map_y), "WHERE THE NEWS HAPPENED", fill=INK, font=faces["section"], anchor="lt")
    draw_map(draw, map_x, map_y + 13, map_w, map_h - 13)
    boxes.append((map_x, map_y + 13, map_x + map_w, map_y + map_h, "map"))

    brief_x = map_x + map_w + 17
    brief_w = right - brief_x
    draw.text((brief_x, map_y), "AROUND THE WORLD — 20 BRIEFS", fill=INK, font=faces["section"], anchor="lt")
    top = map_y + 14
    bgap = 12
    bw = (brief_w - 3 * bgap) // 4
    # Interleave old and new items so every column has a mix of regions.
    groups = [BRIEFS[i::4] for i in range(4)]
    for col, group in enumerate(groups):
        bx = brief_x + col * (bw + bgap)
        by = top
        for tag, text in group:
            by += draw_brief(draw, tag, text, bx, by, bw, faces, boxes) + 2

    footer_y = 978
    date_check = "DATE CHECK — Everything here happened, or was first reported, on Friday 27 November 2026; disputed claims are attributed to those who made them."
    sources = "Reporting: Dow Jones, BBC, Al Jazeera, Financial Times, Kyiv Post and agency reports of 27 November 2026."
    draw.line((MARGIN, footer_y, right, footer_y), fill=INK, width=1)
    draw.text((MARGIN, footer_y + 5), date_check, font=faces["footer"], fill=INK, anchor="lt")
    draw.text((MARGIN, footer_y + 22), sources, font=faces["footer"], fill=INK, anchor="lt")

    # Layout assertions are deliberately geometric: no text box may sit under
    # an illustration, the map, or another text box.
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            overlap = a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]
            if overlap:
                raise AssertionError(f"layout boxes overlap: {a[4]} / {b[4]}")
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or (ROOT / "preview"))
    out.mkdir(parents=True, exist_ok=True)
    image.save(out / "entry.png", format="PNG", optimize=True, compress_level=9)


if __name__ == "__main__":
    build_image()
