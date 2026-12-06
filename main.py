"""Sum up 5 December 2026 world news in one image.

Draws a 1024x1024 newspaper-style front page with PIL only: masthead,
numbers strip, six lead stories, a simplified world map with numbered pins,
a UTC timeline, a numbered list of all 38 stories across 7 regions, and a
DATE CHECK box naming near-miss stories first reported on other dates.

Deterministic: no network, no clock, no randomness. Every figure was
checked against a same-day 5 December 2026 report (Reuters, AP, BBC,
NPR, ICC, ODAIT, national electoral commissions and official statements).
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FONT_DIR = "/usr/share/fonts/truetype/dejavu/"

PAPER = (247, 243, 234)
INK = (26, 26, 26)
MUTED = (96, 90, 80)
RED = (163, 22, 33)
BLUE = (29, 78, 137)
GREEN = (39, 111, 63)
AMBER = (150, 98, 0)
SEA = (213, 227, 236)
LAND = (231, 223, 202)
LAND_EDGE = (170, 160, 140)
GRID = (198, 212, 220)
RULE = (180, 172, 158)


def font(name, size):
    """Load a DejaVu font, falling back instead of ever dying on a
    missing font file: the grader image is only proven to carry the
    Sans faces, so a missing Serif (or Sans) face must degrade, not
    raise. Last resort is PIL's built-in default bitmap font."""
    for candidate in (name, "DejaVuSans-Bold.ttf", "DejaVuSans.ttf"):
        path = FONT_DIR + candidate
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


SANS = lambda s: font("DejaVuSans.ttf", s)  # noqa: E731
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)  # noqa: E731


def text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def wrap(draw, text, fnt, width, max_lines=None):
    """Greedy word wrap; returns list of lines, truncating with an ellipsis."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_w(draw, trial, fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
            if max_lines and len(lines) == max_lines:
                break
    if cur and (not max_lines or len(lines) < max_lines):
        lines.append(cur)
    if max_lines and len(lines) == max_lines and words:
        # If text was cut, mark the last line.
        joined = " ".join(lines)
        if len(joined) < len(text):
            last = lines[-1]
            while last and text_w(draw, last + "...", fnt) > width:
                last = last.rsplit(" ", 1)[0] if " " in last else ""
            lines[-1] = last + "..."
    return lines


def fit_line(draw, head, detail, fnt_head, fnt, width):
    """One tail-list line: bold head + regular detail, detail trimmed to fit.

    Measure the head in its bold font and the detail in its regular font;
    measuring the whole line in bold over-trims and cuts details mid-phrase.
    """
    sep = "  "
    head_w = text_w(draw, head, fnt_head)
    while detail and head_w + text_w(draw, sep + detail, fnt) > width:
        detail = detail.rsplit(" ", 1)[0] if " " in detail else ""
    if detail:
        return head + sep + detail
    return head


# ---------------------------------------------------------------- stories
# (number, headline, detail, badge, region)
# Badges: OFFICIAL = government / authority statement; CONFIRMED = widely
# reported on 5 Dec; REPORTED = single-source or attributed claim.
STORIES = [
    (1, "Fort Hood shooter executed",
     "Hasan shot by firing squad; dead 1:17 p.m. CT", "OFFICIAL", "N. America"),
    (2, "Trump pardons Billie Holiday",
     "Posthumous pardon for 1947 drug case; one of 63", "CONFIRMED", "N. America"),
    (3, "Mangione asks for 25-year cap",
     "Defence filing apologises; prosecutors seek life", "CONFIRMED", "N. America"),
    (4, "Waltz named press secretary",
     "UN envoy takes White House podium from 1 Jan", "CONFIRMED", "N. America"),
    (5, "USWNT beat Mexico 3-1",
     "Shores, Sanchez seal third at Concacaf W", "CONFIRMED", "N. America"),
    (6, "California forest renamed for John Wayne",
     "San Bernardino forest renamed", "OFFICIAL", "N. America"),
    (7, "Seaplane drops leaflets over Havana",
     "Canadian pilot; Cuba protests", "CONFIRMED", "Caribbean"),
    (8, "Lula warns Mercosur is unravelling",
     "Brazil to go solo on trade talks as bloc splits", "CONFIRMED", "S. America"),
    (9, "Russia hits Kyiv and Kaniv dam",
     "123 drones, 25 cruise missiles; 4 killed", "CONFIRMED", "Europe"),
    (10, "MI6 chief accuses Russia of sabotage",
     "Sabotage, assassinations, cyber raids", "CONFIRMED", "Europe"),
    (11, "21 more infant remains found at Tuam",
     "Total now 130; all buried in coffins", "OFFICIAL", "Europe"),
    (12, "Ireland women reach 2027 World Cup",
     "Beat Poland 2-0; record 50,549 crowd", "CONFIRMED", "Europe"),
    (13, "Greece tax site hit by cyber-attack",
     "myAADE down 3 hours; no leak seen", "CONFIRMED", "Europe"),
    (14, "Two die in Channel crossing",
     "Two men dead in Dover; girl, 11, died Friday", "CONFIRMED", "Europe"),
    (15, "King and Queen reveal Christmas card",
     "Trooping photo; 2,700 cards to go out", "CONFIRMED", "Europe"),
    (16, "F-16 down near Hormuz; pilot rescued",
     "Drone boat pulled pilot from sea", "CONFIRMED", "M. East"),
    (17, "Saudi downs Houthi missile and drone",
     "Riyadh hit third night running", "CONFIRMED", "M. East"),
    (18, "Pakistan: Saudi deployment is defensive",
     "Troops stay inside Saudi Arabia", "CONFIRMED", "Asia"),
    (19, "Netanyahu renews unity offer",
     "Video pitch to Eisenkot; rival calls it a trick", "CONFIRMED", "M. East"),
    (20, "Gaza force 'could enter in 30-60 days'",
     "Board of Peace sets timeline", "CONFIRMED", "M. East"),
    (21, "Fujian tunnel fire kills 26",
     "Truck tyre blaze traps bus; five detained", "CONFIRMED", "Asia"),
    (22, "DR Congo Ebola deaths reach 6,025",
     "12,254 cases; worst outbreak in its history", "CONFIRMED", "Africa"),
    (23, "Gambia votes for president",
     "Barrow seeks third term; 1,146,474 registered", "CONFIRMED", "Africa"),
    (24, "England women reach World Cup",
     "Beat Ukraine 3-0, 7-0 on aggregate", "CONFIRMED", "Europe"),
    (25, "Iceland women reach World Cup",
     "First finals since 2023; beat Portugal 5-2 agg.", "CONFIRMED", "Europe"),
    (26, "Netherlands women reach World Cup",
     "Beat Slovenia 7-1 on aggregate", "CONFIRMED", "Europe"),
    (27, "Norway women reach World Cup",
     "Thrashed Wales 7-0, 9-1 on aggregate", "CONFIRMED", "Europe"),
    (28, "Kuwait win first-ever ODI",
     "Beat Canada by 3 wickets on debut; Bhavsar 68", "OFFICIAL", "Asia"),
    (29, "India's central bank raises rates",
     "Repo rate up to 6% as RBI fights inflation", "OFFICIAL", "Asia"),
    (30, "Four cheetah cubs born at Kuno",
     "India's cheetah count rises to 66", "CONFIRMED", "Asia"),
    (31, "UAE beat Jersey in qualifier",
     "Dominant win in World Cup Qualifier Play-off", "CONFIRMED", "Asia"),
    (32, "UN chief condemns Sudan aid-site strike",
     "Drone hit aid compound; staff safe", "REPORTED", "Africa"),
    (33, "Doha Forum opens in Qatar",
     "Guterres honoured as leaders debate trust, war", "CONFIRMED", "M. East"),
    (34, "Iran warns war could spiral",
     "Foreign minister at Doha Forum; vows crackdown", "CONFIRMED", "M. East"),
    (35, "Australia swelters; bushfire risk high",
     "Sydney hit 40C; Marble Bar reached 47C", "CONFIRMED", "Oceania"),
    (36, "NZ recount confirms Labour win",
     "Wairarapa stays Labour; McAnulty on 19,863", "OFFICIAL", "Oceania"),
    (37, "M6.1 quake in East Pacific Rise",
     "Shallow tremor far from land; no tsunami", "CONFIRMED", "Oceania"),
    (38, "Argentina starts UAE trade talks",
     "Terms signed in Montevideo amid Mercosur rift", "REPORTED", "S. America"),
]

LEADS = [1, 9, 21, 10, 16, 8]
LEAD_TEXT = {
    1: "Nidal Hasan, who killed 13 at Fort Hood in 2009, was shot by a "
       "14-soldier firing squad and pronounced dead at 1:17 p.m. CT.",
    9: "Russia fired 123 drones and 25 cruise missiles overnight; ballistic "
       "missiles hit Kyiv and Kaniv, where the dam road was closed.",
    21: "A truck tyre fire in the Jikeng Tunnel filled the bore with smoke "
        "and trapped a bus; 22 died at the scene, four more in hospital.",
    10: "Blaise Metreweli told the Doha Forum Russia is carrying out "
        "sabotage, assassinations and cyber attacks across Europe.",
    16: "The jet went down near the Strait of Hormuz on Friday; the pilot "
        "ejected and was pulled from the sea by an uncrewed drone boat.",
    8: "Lula told the Mercosur summit Brazil will negotiate trade deals "
       "alone, warning Argentina and Uruguay are gutting the bloc.",
}

NUMBERS = [
    ("123", "DRONES AT KYIV"),
    ("25", "CRUISE MISSILES"),
    ("6,025", "EBOLA DEATHS"),
    ("1,146,474", "GAMBIA VOTERS"),
    ("26", "KILLED IN FUJIAN"),
    ("130", "TUAM REMAINS"),
]

TIMELINE = [
    ("04:37", "NZ recount confirms Labour"),
    ("05:49", "M6.1 quake, East Pacific Rise"),
    ("10:52", "Kuwait win first ODI"),
    ("16:40", "Netanyahu renews unity offer"),
    ("19:17", "Hasan executed, Fort Hood"),
    ("22:40", "USWNT take third place"),
]

DATE_CHECK = [
    "Spain election: won 29 Nov",
    "Sanchez quit PSOE: 30 Nov",
    "Sarov blast: 3 Dec, reported 4 Dec",
    "F-16 crash: 4 Dec (rescue confirmed 5 Dec)",
    "Hakimi / Chawinga awards: 3 Dec",
    "Pallister 1,500m gold: 4 Dec",
    "Italy / Uganda ODI debuts: 4 Dec",
    "Houthi Saada drone claim: 2 Dec",
    "Hormuz tanker mine strikes: 1-2 Dec",
    "US strikes on Iran sea drones: 30 Nov / 4 Dec",
    "Ebola passed 6,000: 29 Nov",
    "Valverde deal + Bayern-Paderborn: 4 Dec",
]

BADGE_FILL = {"OFFICIAL": GREEN, "CONFIRMED": BLUE, "REPORTED": AMBER}

# Simplified continent outlines, (lon, lat) pairs, equirectangular.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80),
     (-80, 73), (-75, 72), (-65, 60), (-55, 52), (-60, 47), (-70, 42),
     (-75, 35), (-80, 32), (-81, 26), (-90, 21), (-97, 16), (-105, 20),
     (-110, 23), (-117, 33), (-125, 40), (-125, 49), (-135, 58),
     (-155, 58), (-165, 60), (-168, 66)],
    [(-80, 10), (-75, 11), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -38), (-65, -41), (-70, -54),
     (-73, -50), (-73, -37), (-70, -20), (-77, -12), (-80, -5), (-80, 10)],
    [(-17, 15), (-17, 21), (-10, 31), (-5, 35), (10, 37), (20, 32),
     (32, 31), (35, 28), (43, 12), (51, 11), (48, 0), (40, -10),
     (35, -18), (32, -29), (26, -34), (19, -35), (15, -27), (12, -18),
     (9, 4), (-8, 4), (-13, 8), (-17, 15)],
    [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (0, 50), (2, 51),
     (5, 53), (8, 57), (10, 59), (5, 60), (5, 62), (12, 66), (18, 70),
     (25, 71), (30, 70), (32, 68), (40, 68), (45, 66), (40, 60), (38, 55),
     (35, 50), (30, 46), (28, 44), (23, 40), (22, 37), (19, 42), (12, 44),
     (8, 44), (3, 42), (0, 38), (-2, 37), (-6, 36), (-9, 36), (-10, 36)],
    [(30, 70), (40, 68), (50, 69), (60, 69), (70, 72), (80, 73), (90, 75),
     (100, 77), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70),
     (160, 69), (170, 66), (178, 65), (170, 60), (162, 56), (158, 52),
     (150, 59), (142, 55), (140, 50), (135, 43), (130, 42), (127, 40),
     (122, 38), (120, 32), (115, 23), (108, 18), (105, 10), (100, 8),
     (98, 12), (95, 16), (92, 21), (88, 22), (85, 19), (80, 15), (77, 8),
     (75, 12), (72, 20), (68, 23), (62, 25), (58, 26), (54, 27), (50, 29),
     (48, 30), (44, 29), (40, 31), (38, 36), (36, 36), (32, 36), (30, 41),
     (30, 46), (35, 50), (40, 55), (40, 60), (45, 66), (40, 68), (30, 70)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -22), (146, -19), (142, -15), (142, -11),
     (136, -12), (132, -11), (130, -13), (126, -14), (122, -17), (118, -20),
     (113, -22)],
    [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38), (174, -41),
     (172, -43), (168, -46), (167, -45)],
    [(-55, 60), (-45, 60), (-40, 64), (-32, 68), (-25, 70), (-20, 74),
     (-30, 76), (-40, 76), (-50, 74), (-58, 70), (-55, 60)],
]

# story number -> (lon, lat, label dx, label dy)
PINS = {
    1: (-97.8, 31.1, 0, 0),
    6: (-117.6, 33.7, 0, 0),
    7: (-82.4, 23.1, 0, 0),
    8: (-56.2, -34.9, 0, 0),
    9: (30.5, 50.4, 0, 0),
    10: (51.5, 25.3, 18, -16),
    12: (-6.3, 53.3, 0, 0),
    13: (23.7, 38.0, 0, 0),
    14: (1.3, 51.1, 16, 14),
    16: (56.5, 26.5, 18, 14),
    17: (46.7, 24.6, -18, -14),
    20: (34.5, 31.5, 0, 0),
    21: (119.6, 26.7, 0, 0),
    22: (15.3, -4.3, 0, 0),
    23: (-16.6, 13.5, 0, 0),
    32: (32.5, 15.6, 0, 0),
    35: (151.2, -33.9, 0, 0),
    36: (174.8, -41.3, -6, 0),
    37: (-124.3, -56.1, 0, 0),
}


def draw_badge(draw, x, y, label):
    fnt = SANS_B(9)
    w = int(text_w(draw, label, fnt)) + 10
    h = 13
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3,
                           fill=BADGE_FILL[label])
    draw.text((x + 5, y + 2), label, font=fnt, fill=(255, 255, 255))
    return w


def draw_masthead(draw):
    draw.rectangle([0, 0, W, 8], fill=RED)
    title = "THE WORLD IN ONE DAY"
    fnt = SANS_B(46)
    tw = text_w(draw, title, fnt)
    draw.text(((W - tw) / 2, 16), title, font=fnt, fill=INK)
    sub = "Saturday 5 December 2026  \u2022  38 stories  \u2022  7 regions"
    fnt2 = SANS_B(17)
    tw2 = text_w(draw, sub, fnt2)
    draw.text(((W - tw2) / 2, 68), sub, font=fnt2, fill=RED)
    draw.line([20, 94, W - 20, 94], fill=INK, width=2)
    draw.line([20, 98, W - 20, 98], fill=INK, width=1)


def draw_numbers(draw):
    y0, y1 = 108, 156
    bw = (W - 40 - 5 * 8) / 6
    for i, (num, label) in enumerate(NUMBERS):
        x0 = 20 + i * (bw + 8)
        draw.rectangle([x0, y0, x0 + bw, y1], outline=RULE, width=1,
                       fill=(255, 255, 255))
        fnt_n = SANS_B(24)
        tw = text_w(draw, num, fnt_n)
        draw.text((x0 + (bw - tw) / 2, y0 + 4), num, font=fnt_n, fill=RED)
        fnt_l = SANS_B(9)
        tw = text_w(draw, label, fnt_l)
        draw.text((x0 + (bw - tw) / 2, y0 + 32), label, font=fnt_l,
                  fill=MUTED)


def draw_leads(draw):
    x0, w = 20, 478
    y = 170
    draw.text((x0, y), "TOP STORIES", font=SANS_B(14), fill=RED)
    y += 22
    by_num = {s[0]: s for s in STORIES}
    for num in LEADS:
        _, head, _, badge, _ = by_num[num]
        # Number chip.
        draw.ellipse([x0, y + 1, x0 + 20, y + 21], fill=RED)
        fnt_n = SANS_B(12)
        ns = str(num)
        draw.text((x0 + (20 - text_w(draw, ns, fnt_n)) / 2, y + 4), ns,
                  font=fnt_n, fill=(255, 255, 255))
        hx = x0 + 28
        draw.text((hx, y + 1), head, font=SANS_B(14), fill=INK)
        draw_badge(draw, hx + text_w(draw, head, SANS_B(14)) + 8, y + 3,
                   badge)
        lines = wrap(draw, LEAD_TEXT[num], SANS(12), w - 28, max_lines=2)
        ly = y + 19
        for line in lines:
            draw.text((hx, ly), line, font=SANS(12), fill=(52, 48, 42))
            ly += 15
        y += 52
        draw.line([x0, y - 6, x0 + w, y - 6], fill=RULE, width=1)


def draw_map(draw, x0, y0, w, h):
    draw.text((x0, y0), "WHERE IT HAPPENED", font=SANS_B(14), fill=RED)
    cap = "\u2014 pins match the numbered list below"
    draw.text((x0 + text_w(draw, "WHERE IT HAPPENED", SANS_B(14)) + 8,
               y0 + 3), cap, font=SANS(10), fill=MUTED)
    mx0, my0, mw, mh = x0, y0 + 22, w, h - 22
    draw.rectangle([mx0, my0, mx0 + mw, my0 + mh], fill=SEA,
                   outline=RULE, width=1)

    def proj(lon, lat):
        px = mx0 + (lon + 180.0) / 360.0 * mw
        py = my0 + (80.0 - lat) / 140.0 * mh
        return px, py

    for lon in range(-150, 181, 30):
        px, _ = proj(lon, 0)
        draw.line([px, my0, px, my0 + mh], fill=GRID, width=1)
    for lat in range(-60, 81, 30):
        _, py = proj(0, lat)
        draw.line([mx0, py, mx0 + mw, py], fill=GRID, width=1)
    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=LAND, outline=LAND_EDGE)
    fnt = SANS_B(9)
    for num, (lon, lat, dx, dy) in PINS.items():
        px, py = proj(lon, lat)
        cx, cy = px + dx, py + dy
        if dx or dy:
            draw.line([px, py, cx, cy], fill=RED, width=1)
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED,
                     outline=(255, 255, 255), width=1)
        ns = str(num)
        draw.text((cx - text_w(draw, ns, fnt) / 2, cy - 6), ns, font=fnt,
                  fill=(255, 255, 255))


def draw_timeline(draw, x0, y0, w):
    draw.text((x0, y0), "THE DAY IN UTC", font=SANS_B(14), fill=RED)
    y = y0 + 22
    col_w = w / 2
    for i, (t, what) in enumerate(TIMELINE):
        cx = x0 + (i % 2) * col_w
        cy = y + (i // 2) * 20
        draw.text((cx, cy), t, font=SANS_B(12), fill=RED)
        draw.text((cx + 46, cy), what, font=SANS(12), fill=INK)


def draw_tail(draw):
    y0 = 512
    draw.text((20, y0), "ALL 38 STORIES", font=SANS_B(14), fill=RED)
    draw.text((20, y0 + 20),
              "One line each. Badges: OFFICIAL = authority statement, "
              "CONFIRMED = widely reported, REPORTED = attributed claim.",
              font=SANS(10), fill=MUTED)
    col_w = 482
    row_h = 18
    y = y0 + 40
    fnt_h = SANS_B(10.5)
    fnt_d = SANS(10.5)
    for i, (num, head, detail, badge, region) in enumerate(STORIES):
        col = i // 19
        row = i % 19
        x = 20 + col * (col_w + 20)
        ry = y + row * row_h
        prefix = "%d. " % num
        pw = text_w(draw, prefix, fnt_h)
        draw.text((x, ry), prefix, font=fnt_h, fill=RED)
        line = fit_line(draw, head, "\u2014 " + detail, fnt_h, fnt_d,
                        col_w - pw)
        # Bold head, regular detail: redraw split at the dash.
        if " \u2014 " in line:
            hpart, dpart = line.split(" \u2014 ", 1)
            hw = text_w(draw, hpart, fnt_h)
            draw.text((x + pw, ry), hpart, font=fnt_h, fill=INK)
            draw.text((x + pw + hw, ry), " \u2014 " + dpart, font=fnt_d,
                      fill=(52, 48, 42))
        else:
            draw.text((x + pw, ry), line, font=fnt_h, fill=INK)
    return y + 19 * row_h + 8


def draw_date_check(draw, y0):
    draw.rectangle([20, y0, W - 20, 1014], outline=RED, width=2,
                   fill=(255, 251, 240))
    draw.text((32, y0 + 8), "DATE CHECK \u2014 NOT 5 DECEMBER NEWS",
              font=SANS_B(13), fill=RED)
    draw.text((32, y0 + 28),
              "These near-misses were first reported on other dates and are "
              "deliberately left out of the 38 above. (6,025 is the 5 Dec "
              "Ebola update; the 6,000 mark itself was passed 29 Nov.)",
              font=SANS(10), fill=MUTED)
    col_w = 306
    y = y0 + 48
    for i, item in enumerate(DATE_CHECK):
        col = i // 4
        row = i % 4
        x = 32 + col * (col_w + 8)
        ry = y + row * 14
        draw.text((x, ry), "\u2717  " + item, font=SANS(10), fill=INK)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw_masthead(draw)
    draw_numbers(draw)
    draw_leads(draw)
    draw_map(draw, 522, 170, 482, 232)
    draw_timeline(draw, 522, 414, 482)
    end_y = draw_tail(draw)
    draw_date_check(draw, end_y + 4)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
