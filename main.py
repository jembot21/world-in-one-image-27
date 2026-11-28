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


class ScenePen:
    """Draw in panel coordinates, supersampling only the artwork."""

    def __init__(self, image, scale=4):
        self.pen = ImageDraw.Draw(image)
        self.scale = scale

    def __getattr__(self, name):
        method = getattr(self.pen, name)

        def paint(coords, **kwargs):
            def scaled(value):
                if isinstance(value, (tuple, list)):
                    return tuple(scaled(v) for v in value)
                return round(value * self.scale)
            for key in ("width", "radius"):
                if key in kwargs:
                    kwargs[key] = round(kwargs[key] * self.scale)
            return method(scaled(coords), **kwargs)
        return paint


def scene(draw, kind, x, y, w=118, h=64):
    """Ten wordless editorial scenes, clipped to their original panels."""
    bg = {"eu": "#e8ddd0", "uk": "#dce7df", "ukraine": "#d9e0e9", "storm": "#dbe5eb", "hiv": "#eadfd1", "kenya": "#e9dfc8", "mine": "#d6e2e3", "france": "#eadbd7", "nasdaq": "#dae6dc", "madrid": "#e8dfc9"}[kind]
    panel = Image.new("RGB", ((w + 1) * 4, (h + 1) * 4), bg)
    d = ScenePen(panel)
    cream, dark = "#faf4e5", "#293b42"

    if kind == "eu":
        # A split parliamentary pediment and opposing forces at its sides.
        d.rectangle((25, 25, 94, 55), fill="#aa7760")
        d.polygon([(21, 26), (59, 8), (98, 26)], fill=SLATE)
        d.polygon([(31, 22), (59, 11), (87, 22)], fill=cream)
        d.ellipse((55, 16, 62, 22), fill=OCHRE)
        d.rectangle((24, 27, 95, 30), fill=cream)
        for cx in (30, 43, 69, 82):
            d.rectangle((cx, 31, cx + 6, 50), fill=cream)
            d.rectangle((cx - 1, 30, cx + 7, 33), fill="#d4c7b2")
            d.rectangle((cx - 1, 49, cx + 7, 52), fill="#d4c7b2")
        d.rectangle((53, 35, 65, 54), fill=dark)
        d.rectangle((21, 54, 98, 57), fill=cream)
        d.rectangle((17, 58, 101, 61), fill="#9b8876")
        d.polygon([(60, 7), (56, 23), (62, 29), (56, 38), (62, 47), (57, 61), (64, 61), (67, 46), (61, 38), (67, 28), (61, 21), (65, 9)], fill=bg)
        d.line([(60, 8), (57, 23), (63, 29), (57, 38), (63, 47), (59, 60)], fill=RED, width=1.4)
        d.polygon([(6, 25), (14, 12), (22, 25), (17, 25), (17, 49), (11, 49), (11, 25)], fill=SLATE)
        d.polygon([(97, 39), (102, 39), (102, 15), (108, 15), (108, 39), (113, 39), (105, 52)], fill=RED)
        for fx, fy in ((46, 7), (72, 7)):
            d.line((fx, fy, fx, fy + 8), fill=dark, width=1)
            d.polygon([(fx, fy), (fx + 7, fy + 1), (fx + 7, fy + 5), (fx, fy + 4)], fill=SLATE)

    elif kind == "uk":
        # The shield is a backdrop; three ranks stand in front of it.
        d.polygon([(34, 5), (59, 1), (85, 5), (83, 29), (74, 43), (59, 51), (44, 43), (36, 29)], fill="#8ca996", outline=FOREST, width=1)
        d.polygon([(39, 9), (59, 6), (80, 9), (78, 28), (70, 39), (59, 45), (48, 39), (41, 28)], fill="#c6d5c7")
        d.rectangle((55, 8, 63, 41), fill="#f6edd9")
        d.rectangle((40, 19, 79, 26), fill="#f6edd9")
        d.rectangle((58, 8, 61, 41), fill=RED)
        d.rectangle((40, 21, 79, 24), fill=RED)
        d.rectangle((1, 55, 117, 63), fill="#9aac99")
        for row, (count, left, spacing, top) in enumerate(((8, 11, 13, 22), (7, 16, 14, 33), (6, 21, 15, 44))):
            colour = ("#657c6e", "#435e55", "#293f3b")[row]
            for i in range(count):
                cx = left + i * spacing
                d.ellipse((cx - 2.5, top + 3, cx + 2.5, top + 9), fill="#c3a586")
                d.pieslice((cx - 4, top, cx + 4, top + 9), start=180, end=360, fill=colour)
                d.rectangle((cx - 4.5, top + 3.5, cx + 4.5, top + 5), fill=colour)
                d.polygon([(cx - 3, top + 8), (cx + 3, top + 8), (cx + 5, top + 16), (cx + 3, top + 17), (cx + 2, top + 12), (cx + 2.5, top + 20), (cx + .5, top + 20), (cx, top + 16), (cx - .5, top + 20), (cx - 2.5, top + 20), (cx - 2, top + 12), (cx - 3, top + 17), (cx - 5, top + 16)], fill=colour)
                d.line((cx - 2, top + 12, cx + 2, top + 12), fill="#9da58a", width=.7)

    elif kind == "ukraine":
        # Ukraine's border, a waiting launcher and a flight path that dies away.
        ukraine = [(12, 19), (22, 15), (23, 10), (35, 13), (44, 10), (53, 13), (60, 7), (68, 12), (78, 11), (81, 17), (95, 18), (96, 24), (108, 25), (103, 32), (94, 34), (89, 40), (76, 38), (70, 44), (72, 49), (82, 49), (77, 54), (68, 52), (62, 44), (52, 41), (45, 43), (38, 38), (30, 40), (25, 34), (18, 32), (20, 27), (12, 25)]
        d.polygon(ukraine, fill="#bdc9cf", outline="#8d9fa9", width=1)
        d.line([(42, 36), (53, 35), (58, 30), (64, 30)], fill="#e5d8a5", width=3)
        d.rectangle((1, 56, 117, 63), fill="#839394")
        d.polygon([(14, 48), (45, 48), (53, 53), (53, 59), (12, 59)], fill=dark)
        d.rectangle((43, 43, 53, 53), fill=FOREST)
        d.rectangle((45, 44, 50, 48), fill="#c4d8db")
        for cx in (19, 31, 45):
            d.ellipse((cx - 4, 55, cx + 4, 63), fill=dark)
            d.ellipse((cx - 1.5, 57.5, cx + 1.5, 60.5), fill="#a5b1ad")
        d.line((24, 48, 34, 39), fill=dark, width=3)
        d.line((21, 45, 47, 19), fill=SLATE, width=6)
        d.polygon([(20, 41), (39, 22), (45, 19), (43, 25), (24, 44)], fill=cream, outline=dark, width=.7)
        d.polygon([(39, 22), (47, 17), (43, 25)], fill=RED)
        d.polygon([(23, 36), (16, 38), (20, 44), (27, 42)], fill=SLATE)
        for cx, cy in ((49, 15), (56, 11), (64, 9), (72, 9), (80, 12)):
            d.ellipse((cx - 1, cy - 1, cx + 1, cy + 1), fill=RED)
        d.line((88, 9, 88, 18), fill=RED, width=2)
        d.line((91, 12, 91, 21), fill=RED, width=2)
        d.ellipse((100, 29, 107, 36), outline="#8d9fa9", width=1)

    elif kind == "storm":
        d.rectangle((1, 49, 117, 63), fill="#f2f4ef")
        d.polygon([(4, 51), (18, 47), (40, 49), (57, 46), (73, 50), (91, 46), (117, 50), (117, 63), (1, 63)], fill="#f8f7ee")
        d.rectangle((17, 30, 59, 53), fill="#ae8d73")
        d.rectangle((46, 17, 52, 30), fill=dark)
        d.polygon([(10, 33), (37, 12), (67, 33)], fill=SLATE)
        d.polygon([(10, 31), (37, 11), (67, 31), (61, 34), (37, 19), (16, 35)], fill=cream)
        d.rectangle((32, 37, 42, 54), fill=dark)
        for cx in (21, 47):
            d.rectangle((cx, 36, cx + 8, 44), fill="#f5cf7e", outline=cream, width=1)
            d.line((cx + 4, 36, cx + 4, 44), fill=cream, width=1)
        d.ellipse((12, 50, 32, 57), fill=cream)
        d.ellipse((42, 50, 66, 58), fill=cream)
        # Recognisable swept wings and tail, then a heavy cancellation cross.
        d.polygon([(73, 26), (86, 23), (90, 9), (94, 8), (92, 23), (106, 26), (111, 24), (114, 25), (110, 30), (91, 29), (84, 40), (80, 40), (84, 28), (75, 29)], fill=dark)
        for i in range(21):
            sx, sy = 7 + (i * 23) % 108, 3 + (i * 17) % 53
            d.line((sx, sy, sx - 5, sy + 9), fill="#fcfcf6", width=1.3)
        d.line((79, 12, 109, 42), fill=cream, width=6)
        d.line((109, 12, 79, 42), fill=cream, width=6)
        d.line((79, 12, 109, 42), fill=RED, width=3.5)
        d.line((109, 12, 79, 42), fill=RED, width=3.5)

    elif kind == "hiv":
        africa = [(30, 9), (41, 5), (56, 5), (62, 10), (66, 17), (75, 20), (87, 19), (81, 28), (74, 33), (72, 43), (65, 52), (57, 59), (52, 55), (48, 44), (43, 36), (35, 35), (28, 28), (26, 20)]
        d.polygon(africa, fill="#b4b68a", outline="#7d8c6b", width=1)
        d.line([(57, 14), (64, 24), (63, 35), (67, 42)], fill="#cdd0a5", width=1)
        d.ellipse((60, 40, 67, 47), fill=FOREST, outline=cream, width=1)
        d.polygon([(80, 40), (83, 37), (82, 47), (78, 53), (77, 49)], fill="#b4b68a")
        # A large glass barrel and exposed needle; no medical lettering.
        d.line((17, 47, 57, 7), fill=dark, width=1)
        d.polygon([(15, 40), (37, 18), (47, 28), (25, 50)], fill=cream, outline=SLATE, width=1)
        d.polygon([(18, 40), (29, 29), (38, 38), (27, 49)], fill="#91b7b9")
        for cx, cy in ((29, 25), (33, 21), (25, 29)):
            d.line((cx, cy, cx + 4, cy + 4), fill=SLATE, width=1)
        d.line((37, 18, 47, 28), fill=SLATE, width=2)
        d.line((17, 48, 10, 55), fill=SLATE, width=3)
        d.line((5, 51, 14, 60), fill=SLATE, width=2.5)
        d.rounded_rectangle((83, 25, 106, 57), radius=3, fill=cream, outline=SLATE, width=1)
        d.rectangle((85, 39, 104, 54), fill="#99b6b5")
        d.rectangle((82, 19, 107, 27), fill=SLATE)
        d.line((86, 21, 103, 21), fill="#acbbc0", width=1)
        d.rectangle((83, 33, 106, 46), fill="#eee6ce")
        d.line((94, 35, 94, 44), fill=RED, width=2.5)
        d.line((90, 39.5, 98, 39.5), fill=RED, width=2.5)
        d.line((87, 49, 87, 53), fill=cream, width=1.3)

    elif kind == "kenya":
        d.polygon([(12, 22), (59, 4), (106, 22)], fill="#b3996d")
        d.polygon([(26, 19), (59, 8), (92, 19)], fill=cream)
        d.rectangle((16, 23, 102, 27), fill="#b3996d")
        for cx in (22, 38, 74, 90):
            d.rectangle((cx, 29, cx + 6, 51), fill=cream)
            d.rectangle((cx - 2, 28, cx + 8, 31), fill="#c6b28c")
            d.rectangle((cx - 2, 49, cx + 8, 52), fill="#c6b28c")
        d.rectangle((51, 29, 67, 52), fill="#a49173")
        d.rectangle((13, 53, 105, 56), fill="#b3996d")
        d.rectangle((8, 57, 110, 60), fill="#9b835f")
        d.line((59, 17, 59, 53), fill=dark, width=3)
        d.ellipse((56.5, 14, 61.5, 19), fill=OCHRE, outline=dark, width=.8)
        d.line((32, 22, 87, 33), fill=dark, width=2)
        for cx, cy in ((33, 23), (85, 33)):
            d.line((cx, cy, cx - 10, cy + 13), fill=dark, width=.8)
            d.line((cx, cy, cx + 10, cy + 13), fill=dark, width=.8)
            if cx == 33:
                d.polygon([(cx - 11, cy + 13), (cx + 10, cy + 13), (cx + 6, cy + 19), (cx - 5, cy + 19)], fill=OCHRE, outline=dark, width=1)
            else:
                d.polygon([(cx - 11, cy + 10), (cx + 11, cy + 16), (cx + 5, cy + 21), (cx - 6, cy + 18)], fill=RED, outline=dark, width=1)
        d.polygon([(54, 51), (64, 51), (69, 55), (49, 55)], fill=dark)

    elif kind == "mine":
        d.polygon([(1, 45), (10, 25), (31, 9), (49, 5), (68, 13), (83, 34), (86, 48)], fill="#7d8278")
        for pts in ([(13, 25), (29, 18), (25, 35)], [(47, 8), (60, 18), (49, 22)], [(68, 24), (77, 37), (64, 33)]):
            d.polygon(pts, fill="#92978a")
        d.rounded_rectangle((22, 20, 67, 58), radius=15, fill="#182d32")
        d.line([(19, 50), (21, 25), (29, 17), (60, 17), (69, 26), (71, 51)], fill="#8c6947", width=6)
        d.line((20, 27, 69, 27), fill="#c19c68", width=4)
        for cx in (22, 68):
            d.line((cx, 31, cx, 48), fill="#c19c68", width=2)
            d.ellipse((cx - 1, 23, cx + 1, 25), fill=dark)
        d.polygon([(28, 40), (61, 40), (68, 46), (87, 51), (117, 54), (117, 63), (1, 63), (1, 54), (20, 48)], fill="#63969f")
        for line in (((29, 44), (40, 43), (52, 45), (61, 44)), ((19, 52), (33, 50), (46, 52), (57, 50)), ((47, 58), (66, 56), (84, 59), (109, 58))):
            d.line(line, fill="#d1e5df", width=1.2)
        # Abandoned lamp helmet on the ledge, and exposed gold ore.
        d.pieslice((82, 32, 106, 56), start=180, end=360, fill="#d8ab44", outline=dark, width=1)
        d.rectangle((79, 44, 108, 47), fill="#edc66d", outline=dark, width=.7)
        d.rectangle((91, 32, 97, 40), fill=SLATE)
        d.ellipse((91, 34, 97, 40), fill=cream, outline=dark, width=.7)
        d.polygon([(98, 36), (113, 30), (113, 44), (98, 39)], fill="#eee2b0")
        d.ellipse((92, 35, 96, 39), fill=cream)
        for pts in ([(82, 53), (87, 49), (92, 52), (90, 56), (84, 57)], [(99, 51), (103, 49), (107, 52), (105, 55), (100, 55)], [(94, 59), (98, 56), (102, 59), (99, 62)]):
            d.polygon(pts, fill="#e7bd54", outline="#886c35", width=.7)

    elif kind == "france":
        d.rectangle((1, 52, 117, 63), fill="#c4b6a6")
        d.rectangle((7, 36, 63, 54), fill="#9a9e96")
        d.polygon([(7, 36), (21, 29), (21, 36), (35, 29), (35, 36), (49, 29), (49, 36)], fill="#9a9e96")
        for cx, top in ((13, 16), (31, 12), (50, 22)):
            d.rectangle((cx, top, cx + 6, 35), fill=SLATE)
            d.rectangle((cx - 1, top, cx + 7, top + 3), fill=dark)
            d.ellipse((cx - 4, top - 7, cx + 7, top - 2), fill="#c9bfaf")
        for cx in (12, 24, 36, 48):
            d.rectangle((cx, 42, cx + 6, 48), fill="#e6dbb9")
        # Open arch and cross-braced taper make the Paris silhouette specific.
        d.polygon([(91, 24), (94, 24), (96, 39), (101, 51), (106, 59), (99, 59), (94, 49), (91, 49), (86, 59), (79, 59), (85, 51), (89, 39)], fill=dark)
        d.line((92.5, 20, 92.5, 29), fill=dark, width=1)
        d.line((86, 44, 99, 44), fill=dark, width=2)
        d.line((83, 52, 103, 52), fill=dark, width=2)
        d.line((90, 32, 95, 39), fill=bg, width=.7)
        d.line((95, 32, 89, 40), fill=bg, width=.7)
        d.line([(7, 8), (24, 15), (39, 12), (55, 27), (70, 26), (86, 36), (110, 43)], fill=cream, width=5)
        d.line([(7, 8), (24, 15), (39, 12), (55, 27), (70, 26), (86, 36), (110, 43)], fill=RED, width=2.5)
        d.polygon([(104, 36), (113, 44), (101, 46)], fill=RED)

    elif kind == "nasdaq":
        # The sun is a second rising motif behind a clean market chart.
        d.ellipse((33, 5, 85, 57), fill="#e3c77b")
        for line in (((59, 1), (59, 4)), ((28, 13), (32, 16)), ((88, 13), (92, 10)), ((21, 30), (27, 30)), ((91, 30), (97, 30))):
            d.line(line, fill=OCHRE, width=1)
        d.rectangle((1, 53, 117, 63), fill="#b4c5b0")
        for yy in (22, 37, 52):
            d.line((9, yy, 110, yy), fill="#bccbb6", width=.6)
        for cx, top in ((13, 43), (31, 36), (49, 28), (67, 20), (85, 11)):
            d.rectangle((cx, top, cx + 12, 55), fill=FOREST)
            d.rectangle((cx, top, cx + 3, 55), fill="#739778")
            d.line((cx, top, cx + 12, top), fill="#304f40", width=.8)
        d.line([(9, 39), (29, 31), (47, 24), (65, 15), (105, 5)], fill=cream, width=5)
        d.line([(9, 39), (29, 31), (47, 24), (65, 15), (105, 5)], fill=FOREST, width=2.5)
        d.polygon([(98, 3), (110, 3), (106, 15)], fill=FOREST)
        d.line((8, 56, 109, 56), fill=dark, width=1)

    elif kind == "madrid":
        d.rectangle((1, 1, 117, 36), fill="#6e8290")
        d.ellipse((6, 15, 113, 62), fill="#344b59")
        d.arc((6, 15, 113, 62), start=180, end=360, fill=cream, width=3)
        d.arc((11, 22, 108, 61), start=180, end=360, fill="#bdad8d", width=2)
        for cx in range(18, 105, 7):
            d.ellipse((cx, 31 + abs(cx - 59) * .09, cx + 1.5, 33 + abs(cx - 59) * .09), fill="#e9dfbc")
        d.ellipse((8, 35, 112, 82), fill=FOREST)
        d.line((10, 55, 110, 55), fill="#c4d3bb", width=.7)
        for cx in (13, 104):
            d.line((cx, 9, cx, 37), fill=dark, width=1.5)
            d.rectangle((cx - 8, 7, cx + 7, 13), fill=dark)
            for fx in (cx - 6, cx - 2, cx + 2):
                d.rectangle((fx, 8, fx + 2, 11), fill="#f9e9b1")
        # Perspective net: back plane, diagonal roof ties, and bright front posts.
        d.rectangle((72, 34, 104, 51), fill="#829887")
        for gx in range(73, 105, 5):
            d.line((gx, 34, gx, 51), fill="#e4e6cf", width=.55)
        for gy in range(35, 52, 4):
            d.line((72, gy, 104, gy), fill="#e4e6cf", width=.55)
        for gx in range(67, 101, 5):
            d.line((gx, 30, gx + 5, 34), fill="#e4e6cf", width=.55)
        d.line([(67, 51), (67, 30), (99, 30), (99, 51)], fill=cream, width=2)
        d.line((99, 30, 104, 34, 104, 51, 99, 51), fill=cream, width=1)
        d.ellipse((30, 39, 53, 62), fill=cream, outline=dark, width=1)
        d.polygon([(41, 45), (46, 48), (44, 53), (38, 53), (36, 48)], fill=dark)
        for line in (((41, 45), (41, 40)), ((46, 48), (51, 46)), ((44, 53), (47, 59)), ((38, 53), (35, 59)), ((36, 48), (31, 46))):
            d.line(line, fill=dark, width=.8)
        d.line((19, 48, 26, 47), fill=cream, width=1)
        d.line((18, 54, 25, 53), fill=cream, width=1)

    d.rectangle((0, 0, w, h), outline=INK, width=1)
    draw._image.paste(panel.resize((w + 1, h + 1), Image.Resampling.LANCZOS), (x, y))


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
    """Simplified geographic coastlines with one shared projection for pins."""
    scale = 4
    panel = Image.new("RGB", ((w + 1) * scale, (h + 1) * scale), PALE_BLUE)
    d = ScenePen(panel, scale)
    land, coast = "#a2b59f", "#7e9789"

    def project(lon, lat):
        return (8 + (lon + 180) / 360 * (w - 16),
                6 + (84 - lat) / 142 * (h - 31))

    # Coordinates follow the major capes, peninsulas and continental shelves.
    # Equirectangular projection keeps every marker tied to its real location.
    coasts = [
        # North America: Alaska, Labrador, Florida, California, Central America.
        [(-168, 72), (-153, 71), (-141, 69), (-133, 70), (-125, 72), (-117, 72), (-112, 69), (-101, 73), (-90, 71), (-84, 67), (-78, 69), (-70, 62), (-64, 60), (-59, 54), (-56, 52), (-60, 47), (-66, 47), (-70, 44), (-74, 40), (-76, 35), (-81, 29), (-81, 25), (-84, 30), (-90, 30), (-97, 26), (-97, 22), (-91, 18), (-87, 21), (-86, 16), (-83, 15), (-83, 10), (-78, 9), (-77, 7), (-81, 8), (-85, 10), (-88, 15), (-96, 16), (-105, 20), (-110, 24), (-114, 29), (-111, 23), (-115, 27), (-117, 32), (-122, 38), (-125, 48), (-130, 54), (-138, 59), (-145, 60), (-153, 58), (-161, 56), (-166, 54), (-164, 59), (-168, 61), (-165, 65), (-168, 66), (-168, 72)],
        # Greenland and Canadian Arctic islands.
        [(-73, 60), (-61, 61), (-48, 67), (-40, 72), (-22, 77), (-20, 82), (-34, 84), (-49, 82), (-61, 77), (-66, 70)],
        [(-82, 67), (-74, 69), (-65, 74), (-73, 80), (-85, 77), (-90, 72)],
        [(-119, 74), (-110, 78), (-99, 78), (-100, 73), (-109, 71)],
        [(-97, 78), (-88, 82), (-77, 83), (-79, 78), (-88, 76)],
        # South America: Guianas, Brazil, Rio de la Plata, Andes, Cape Horn.
        [(-81, 12), (-73, 11), (-70, 12), (-62, 10), (-59, 8), (-52, 4), (-50, 0), (-43, -3), (-35, -5), (-35, -10), (-39, -17), (-41, -22), (-48, -26), (-53, -33), (-57, -36), (-62, -40), (-65, -47), (-68, -54), (-67, -56), (-73, -54), (-75, -48), (-74, -40), (-72, -32), (-71, -24), (-75, -16), (-78, -9), (-81, -4), (-80, 2), (-77, 7)],
        # Africa, including the Gulf of Guinea, Horn and Cape of Good Hope.
        [(-17, 21), (-17, 15), (-15, 11), (-13, 8), (-8, 5), (1, 5), (9, 4), (10, -2), (13, -6), (13, -13), (12, -18), (15, -24), (18, -30), (20, -35), (27, -34), (33, -27), (35, -20), (40, -16), (40, -10), (43, -2), (50, 10), (51, 12), (44, 11), (40, 16), (36, 22), (33, 30), (32, 31), (25, 32), (20, 31), (12, 33), (10, 37), (3, 37), (-1, 36), (-6, 35), (-10, 30), (-13, 28)],
        # Europe and Asia: Scandinavia, Iberia, Italy, Arabia, India, Indochina.
        [(-10, 36), (-9, 43), (-2, 44), (-5, 48), (1, 51), (8, 54), (8, 58), (5, 59), (7, 64), (16, 70), (26, 71), (31, 70), (31, 65), (24, 61), (29, 60), (35, 65), (43, 67), (49, 69), (59, 68), (68, 73), (81, 73), (96, 77), (109, 77), (117, 73), (129, 72), (142, 72), (154, 69), (166, 69), (178, 65), (179, 60), (170, 60), (163, 55), (157, 51), (156, 58), (149, 59), (145, 55), (141, 50), (141, 45), (135, 43), (132, 40), (130, 33), (127, 35), (126, 40), (121, 40), (122, 33), (121, 29), (117, 24), (110, 20), (107, 21), (108, 16), (105, 10), (102, 9), (103, 3), (101, 1), (99, 7), (98, 14), (94, 17), (92, 22), (88, 22), (85, 19), (80, 9), (77, 8), (73, 17), (70, 21), (68, 24), (61, 25), (57, 25), (57, 22), (52, 16), (45, 13), (42, 17), (36, 28), (34, 30), (35, 35), (29, 37), (26, 40), (24, 40), (25, 35), (22, 36), (20, 40), (17, 42), (18, 40), (16, 38), (13, 42), (12, 45), (7, 44), (3, 43), (0, 40), (-1, 37)],
        # Britain, Ireland, Iceland and Mediterranean islands.
        [(-6, 50), (-5, 54), (-6, 58), (-3, 59), (-2, 56), (0, 53), (1, 51)],
        [(-10, 51), (-10, 55), (-7, 56), (-6, 53), (-7, 51)],
        [(-24, 64), (-22, 67), (-16, 66), (-13, 65), (-18, 63)],
        [(8, 42), (10, 42), (9, 39), (8, 39)],
        [(12, 38), (16, 38), (15, 36)],
        # Japan, Taiwan, Sri Lanka, Madagascar.
        [(130, 31), (132, 34), (136, 35), (140, 41), (142, 45), (145, 44), (143, 40), (141, 36), (136, 33)],
        [(121, 25), (122, 24), (121, 22), (120, 22)],
        [(80, 10), (82, 8), (81, 6), (80, 7)],
        [(49, -12), (50, -17), (47, -25), (44, -25), (44, -20)],
        # Maritime Southeast Asia: Sumatra, Java, Borneo, Sulawesi, Philippines.
        [(95, 6), (99, 2), (103, -3), (106, -6), (102, -5), (98, -1)],
        [(105, -6), (111, -7), (115, -8), (114, -9), (108, -8)],
        [(109, 7), (116, 7), (119, 4), (117, 0), (114, -4), (110, -3), (108, 1)],
        [(120, 2), (125, 2), (123, 0), (122, -2), (124, -4), (122, -5), (120, -2), (119, -4), (119, 0)],
        [(120, 19), (123, 18), (123, 14), (126, 9), (125, 6), (122, 8), (123, 12), (120, 15)],
        [(117, -8), (120, -8), (122, -9), (125, -9), (125, -10), (120, -9)],
        # New Guinea, Australia, Tasmania, New Zealand.
        [(131, -1), (137, -2), (141, -3), (147, -6), (151, -10), (145, -9), (141, -8), (136, -5), (132, -4)],
        [(113, -22), (114, -27), (115, -34), (121, -35), (127, -33), (132, -32), (137, -35), (139, -38), (146, -39), (151, -34), (153, -28), (150, -23), (146, -18), (143, -11), (141, -11), (140, -17), (136, -15), (132, -12), (129, -15), (124, -15), (120, -18), (115, -20)],
        [(144, -40), (148, -41), (147, -44), (145, -43)],
        [(173, -35), (176, -38), (178, -38), (175, -41), (173, -40)],
        [(173, -41), (172, -44), (168, -47), (166, -46), (169, -43)],
        # Cuba and Hispaniola.
        [(-85, 22), (-80, 23), (-75, 20), (-79, 20)],
        [(-74, 20), (-68, 19), (-71, 18)],
    ]
    for shape in coasts:
        d.polygon([project(lon, lat) for lon, lat in shape], fill=land, outline=coast, width=.45)

    # Preserve ocean space and orient the projection with a quiet equator.
    eq = project(0, 0)[1]
    for xx in range(9, w - 8, 7):
        d.line((xx, eq, xx + 2, eq), fill="#c5d3cf", width=.4)

    # Brief locations, with multi-region tariffs represented on three continents.
    briefs = [
        (96.1, 19.8), (-.12, 51.5), (116.4, 39.9), (4.35, 50.85), (-47.9, -15.8),
        (-122.1, 37.4), (23.7, -2.9), (-71.2, 46.8), (121.5, 25.0),
        (13.4, 52.5), (34.5, 31.5), (35.1, 47.8), (42.6, 16.9), (56.3, 26.6),
        (-2.5, 54.5), (174.8, -41.3), (31.2, 30.0), (-77.0, 38.9),
        (116.4, 39.9), (67.0, 24.9), (127.0, 37.6),
    ]
    for lon, lat in sorted(set(briefs)):
        px, py = project(lon, lat)
        d.ellipse((px - 1.7, py - 1.7, px + 1.7, py + 1.7), fill=FOREST, outline="#faf4e5", width=.45)

    # Small coastal callouts separate Europe's dense cluster while leader lines
    # terminate at the actual coordinates. All other red pins sit on location.
    leads = [
        (4.35, 50.85, 0, -12), (-.12, 51.5, -11, -6), (30.52, 50.45, 8, -7),
        (-93.3, 44.9, 0, 0), (28.3, -15.4, 0, 0), (39.7, -4.0, 0, 0),
        (117.0, -2.0, 0, 0), (2.35, 48.86, -7, 7),
        (-74.0, 40.7, 0, 0), (-3.7, 40.4, -12, 4),
    ]
    for lon, lat, dx, dy in leads:
        px, py = project(lon, lat)
        qx, qy = px + dx, py + dy
        if dx or dy:
            d.line((px, py, qx, qy), fill=RED, width=.65)
            d.ellipse((px - .65, py - .65, px + .65, py + .65), fill=RED)
        d.ellipse((qx - 2, qy - 2, qx + 2, qy + 2), fill=RED, outline="#faf4e5", width=.6)
    d.rectangle((0, 0, w, h), outline=SLATE, width=1)
    draw._image.paste(panel.resize((w + 1, h + 1), Image.Resampling.LANCZOS), (x, y))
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
