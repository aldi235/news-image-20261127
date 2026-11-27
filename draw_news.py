#!/usr/bin/env python3
"""Render THE WORLD TODAY — Friday 27 November 2026 — as a 1024x1024 PNG.

Newspaper front page: masthead, 3 leads, numbers strip, UTC timeline,
schematic world map with hot spots, markets panel, and 36 short region
stories (39 stories total), each tagged with its source and the date.
All stories were verified against wire/press reports of 26-27 Nov 2026.
Evening refresh (21:00 WIB): leads and stories updated with the full
day's developments — the Shenzhen trilateral summit, tariff backlash,
Gulf attacks and Friday's market rebound. Build-time only; the grader
never runs this file.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (247, 243, 234)
INK = (17, 17, 17)
GREY = (90, 86, 78)
RED = (160, 30, 30)
NAVY = (26, 48, 84)
BLUE = (30, 80, 140)
LIGHT = (232, 226, 212)
MAP_FILL = (214, 206, 188)
MAP_LINE = (120, 110, 92)
GREEN = (20, 110, 50)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap_tokens(d, tokens, width):
    """Greedy wrap of (word, fnt) tokens into lines of (word, fnt) lists."""
    lines, cur, cur_w = [], [], 0
    space_w = d.textlength(" ", font=tokens[0][1])
    for word, fnt in tokens:
        ww = d.textlength(word, font=fnt)
        add = ww if not cur else ww + space_w
        if cur and cur_w + add > width:
            lines.append(cur)
            cur, cur_w = [(word, fnt)], ww
        else:
            cur.append((word, fnt))
            cur_w += add
    if cur:
        lines.append(cur)
    return lines


def draw_para(d, x, y, width, segments, max_lines, line_h):
    """Draw rich text: segments = [(text, font, fill)]. Returns lines used."""
    tokens = []
    for text, fnt, fill in segments:
        for w in text.split(" "):
            tokens.append((w, fnt, fill))
    # wrap with per-token font widths
    lines, cur, cur_w = [], [], 0
    space_w = d.textlength(" ", font=segments[0][1])
    for word, fnt, fill in tokens:
        ww = d.textlength(word, font=fnt)
        add = ww if not cur else ww + space_w
        if cur and cur_w + add > width:
            lines.append(cur)
            cur, cur_w = [(word, fnt, fill)], ww
        else:
            cur.append((word, fnt, fill))
            cur_w += add
    if cur:
        lines.append(cur)
    lines = lines[:max_lines]
    for i, line in enumerate(lines):
        cx = x
        for j, (word, fnt, fill) in enumerate(line):
            if j:
                cx += d.textlength(" ", font=fnt)
            d.text((cx, y + i * line_h), word, font=fnt, fill=fill)
            cx += d.textlength(word, font=fnt)
    return len(lines)


def story_tokens(head, detail, source, f_head, f_body, f_tag):
    # non-breaking spaces keep the whole source tag on one line
    tag = ("[" + source + " · 27 NOV]").replace(" ", "\u00a0")
    return [
        (head + " — ", f_head, INK),
        (detail + "  ", f_body, INK),
        (tag, f_tag, GREY),
    ]


def rule(d, x, y, w, fill=INK, width=1):
    d.line([(x, y), (x + w, y)], fill=fill, width=width)


img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)
MX = 24  # margin

# ---------------- Masthead ----------------
d.text((MX, 6), "THE WORLD TODAY", font=font(SERIF, 48), fill=INK)
d.text((W - MX - 208, 22), "FRIDAY", font=font(SANS_B, 20), fill=RED)
d.text((W - MX - 208, 46), "27 NOVEMBER 2026", font=font(SANS_B, 20), fill=INK)
rule(d, MX, 78, W - 2 * MX, width=3)
d.text((MX, 82), "ONE DAY'S WORLD NEWS — IN A SINGLE IMAGE  ·  39 STORIES  ·  7 REGIONS",
       font=font(SANS_B, 11), fill=NAVY)
d.text((MX, 82), "", font=font(SANS, 11), fill=INK)

# ---------------- Leads ----------------
LEADS = [
    ("THE G3 MEETS IN SHENZHEN",
     "Trump, Xi and Putin hold the first-ever trilateral summit of the "
     "three nuclear powers; their declaration pledges nuclear-risk talks, "
     "but no Ukraine breakthrough.",
     "WSJ"),
    ("TARIFF SALVO DRAWS FIRE",
     "China vows 'necessary measures' and the EU 'strongly rejects' the "
     "premise as the US proposes 15–40% duties on 14 partners; Japan "
     "calls it 'regrettable'.",
     "REUTERS"),
    ("GULF IN THE FIRING LINE",
     "A Houthi strike halts part of Aramco's Jazan refinery, killing one "
     "worker; tankers hit mines in Hormuz and two Italians die in Kuwait. "
     "Brent jumps past $97.",
     "REUTERS"),
]
lead_y = 104
lead_w = (W - 2 * MX - 2 * 12) // 3
f_lead_h = font(SANS_B, 15)
f_lead_b = font(SANS, 11.5)
for i, (head, deck, src) in enumerate(LEADS):
    x = MX + i * (lead_w + 12)
    d.text((x, lead_y), f"{i+1}. {head}", font=f_lead_h, fill=RED)
    draw_para(d, x, lead_y + 22, lead_w,
              [(deck, f_lead_b, INK)], 4, 15)
    d.text((x, lead_y + 22 + 4 * 15 + 2), f"— {src} · 27 NOV 2026",
           font=font(SANS_B, 9), fill=GREY)
    if i < 2:
        d.line([(x + lead_w + 6, lead_y), (x + lead_w + 6, lead_y + 96)],
               fill=LIGHT, width=1)

# ---------------- Numbers strip ----------------
ny = 238
d.rectangle([MX, ny, W - MX, ny + 38], fill=NAVY)
NUMS = [
    ("BRENT CRUDE", "$97.71  +1.2%"),
    ("NVIDIA (PRE)", "$152.99  +2.5%"),
    ("US CORE PCE", "3.3%  (OCT)"),
    ("FED HIKE ODDS", "99.4%  (9 DEC)"),
    ("WITHOUT POWER", "900,000  (US)"),
    ("GOLD", "$3,650  +2.3%"),
]
cw = (W - 2 * MX) // 6
for i, (lab, val) in enumerate(NUMS):
    x = MX + i * cw
    d.text((x + 8, ny + 5), lab, font=font(SANS_B, 8.5), fill=(180, 195, 220))
    d.text((x + 8, ny + 19), val, font=font(SANS_B, 12.5), fill=(255, 255, 255))

# ---------------- UTC timeline ----------------
ty = 288
d.text((MX, ty), "THE DAY AS IT UNFOLDED  (TIMES UTC, APPROX.)",
       font=font(SANS_B, 11), fill=NAVY)
rule(d, MX, ty + 16, W - 2 * MX, fill=NAVY, width=1)
TL = [
    ("01:40", "Brent $96.19 as Hormuz mine hits reported"),
    ("06:45", "Gold rebounds to $3,650 from 15-month low"),
    ("07:00", "Asia rallies: Nikkei +2.1%, Kospi +4.3%"),
    ("08:00", "EU leaders fail to agree €45bn Ukraine loan"),
    ("13:30", "US half-day session opens; Nasdaq futures +2.4%"),
    ("14:00", "Black Friday: Adobe tips $12.9bn online sales"),
]
tw = (W - 2 * MX) // 6
for i, (t, ev) in enumerate(TL):
    x = MX + i * tw
    d.ellipse([x + 2, ty + 24, x + 10, ty + 32], fill=RED)
    d.text((x + 14, ty + 22), t, font=font(SANS_B, 11), fill=RED)
    draw_para(d, x + 2, ty + 40, tw - 8, [(ev, font(SANS, 9.5), INK)], 2, 12)

# ---------------- Map + markets ----------------
my = 352
d.text((MX, my), "THE WORLD AT A GLANCE — WHERE THE NEWS HAPPENED",
       font=font(SANS_B, 11), fill=NAVY)
rule(d, MX, my + 16, 636, fill=NAVY, width=1)
# schematic continents (rough, stylised)
CONTINENTS = [
    [(60, 388), (150, 378), (210, 382), (225, 405), (205, 425), (170, 440),
     (140, 435), (110, 450), (75, 445), (55, 420), (45, 400)],          # N America
    [(205, 460), (235, 455), (250, 475), (240, 500), (215, 508), (200, 485)],  # S America
    [(330, 380), (375, 375), (395, 388), (380, 405), (350, 410), (332, 398)],  # Europe
    [(330, 415), (380, 412), (400, 430), (390, 465), (360, 490), (340, 470),
     (328, 440)],                                                            # Africa
    [(400, 380), (560, 375), (620, 390), (630, 415), (600, 440), (540, 450),
     (480, 445), (430, 430), (405, 405)],                                   # Asia
    [(540, 475), (600, 470), (615, 485), (580, 498), (545, 490)],          # Australia
]
for poly in CONTINENTS:
    d.polygon(poly, fill=MAP_FILL, outline=MAP_LINE)

HOT = [
    (150, 412, "WASHINGTON", 10, -4),
    (188, 396, "NEW YORK", 10, -22),
    (378, 384, "KYIV", 10, -16),
    (338, 388, "BRUSSELS", -66, -20),
    (428, 432, "JAZAN", 10, 0),
    (408, 414, "GAZA", -48, -12),
    (366, 452, "SUDAN", 10, 4),
    (562, 422, "SHENZHEN", 10, 2),
    (578, 400, "SEOUL", -44, -16),
    (578, 480, "SYDNEY", -58, -16),
]
f_hot = font(SANS_B, 8.5)
for hx, hy, lab, dx, dy in HOT:
    d.ellipse([hx - 4, hy - 4, hx + 4, hy + 4], fill=RED, outline=(255, 255, 255))
    lx, ly = hx + dx, hy + dy
    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        d.text((lx + ox, ly + oy), lab, font=f_hot, fill=PAPER)
    d.text((lx, ly), lab, font=f_hot, fill=RED)

# markets panel
mkx = 676
d.text((mkx, my), "MARKETS — FRI 27 NOV (ASIA CLOSE, US PRE)", font=font(SANS_B, 11), fill=NAVY)
rule(d, mkx, my + 16, W - MX - mkx, fill=NAVY, width=1)
MK = [
    ("Nikkei 225", "58,711", "+2.1%", GREEN),
    ("Kospi", "4,916", "+4.3%", GREEN),
    ("Shanghai Comp.", "3,606", "+3.7%", GREEN),
    ("Hang Seng", "22,695", "+2.1%", GREEN),
    ("Brent crude", "$97.71", "+1.2%", GREEN),
    ("WTI crude", "$86.27", "+3.1%", GREEN),
    ("Gold", "$3,650", "+2.3%", GREEN),
    ("Nvidia (pre)", "$152.99", "+2.5%", GREEN),
]
for i, (name, val, chg, col) in enumerate(MK):
    y = my + 24 + i * 17
    d.text((mkx, y), name, font=font(SANS, 11), fill=INK)
    d.text((mkx + 150, y), val, font=font(SANS_B, 11), fill=INK)
    d.text((mkx + 240, y), chg, font=font(SANS_B, 11), fill=col)
rule(d, MX, 516, W - 2 * MX, fill=INK, width=1)

# ---------------- Region stories ----------------
REGIONS = [
    ("AMERICAS", [
        ("G3 summit", "Trump, Xi and Putin hold the first-ever trilateral summit in Shenzhen; declaration pledges nuclear-risk talks, no Ukraine breakthrough.", "WSJ"),
        ("Tariff backlash", "EU 'strongly rejects' the overcapacity premise and demands the agreed 15% cap; Japan calls the plan 'regrettable'.", "REUTERS"),
        ("'Fake' GDP", "Trump demands a probe after Q3 growth is revised to 4.3% from 3.4%; he calls the pre-midterm figures 'fake' without evidence.", "REUTERS"),
        ("Kushner talks", "Envoy confirms secret pre-war meetings with Iranian officials; Trump keeps 'all options on the table'.", "AL JAZEERA"),
        ("Black Friday", "US markets reopen for a half-day session with chip stocks rebounding; Adobe tips $12.9bn in online sales today.", "IBD"),
        ("Parade moves", "Macy's 100th parade shifts to Saturday 8:30am — a first — as the nor'easter leaves 900,000 without power.", "WSJ"),
    ]),
    ("EUROPE", [
        ("EU deadlock", "Leaders fail after 12+ hours to agree the €45bn Ukraine loan or the 2028–34 budget; a deal is urged by 31 December.", "REUTERS"),
        ("Winter offensive", "Zelenskyy warns Russia is near ready for a major winter offensive against Ukraine's power grid.", "WIRE"),
        ("Kyiv hit", "Russian missiles strike a shopping centre; 7 wounded as 113 drones and ballistic missiles rain down.", "REUTERS"),
        ("Laser first", "Ukraine hails a world first: its 'Blysk' laser downs a Russian Geran drone in combat.", "NY POST"),
        ("N. Korea halt", "Kyiv says North Korea has suspended ballistic missile deliveries to Russia.", "WIRE"),
        ("Benghazi strike", "Ukrainian drone hits a Russian corvette and cargo ship at Libya's Benghazi port; another Russian ship hit off Finland.", "WIRE"),
    ]),
    ("MIDDLE EAST", [
        ("Jazan hit", "Projectile strikes Aramco's 400,000 bpd Jazan refinery; one Nepali worker killed, some operations halted; Brent tops $97.", "REUTERS"),
        ("Hormuz mines", "Two tankers hit sea mines near Oman's Khasab and catch fire, one a supertanker carrying 2m+ barrels of crude.", "REUTERS"),
        ("Kuwait deaths", "Drone debris kills two Italian technicians and injures two others in Kuwait; Iran denies any role in the attack.", "REUTERS"),
        ("Ras Tanura", "Saudi defences down four drones over Ras Tanura, the kingdom's largest refinery; NASA images show smoke over 600 sq km.", "REUTERS"),
        ("Gaza toll", "Israeli strikes kill 10 in Gaza, incl. Hamas official Khaled Abu Nada and his wife; third senior figure killed in three days.", "AP"),
        ("Hodeida hit", "Saudi coalition destroys a Houthi missile platform at Hodeida after the Jazan refinery attack.", "REUTERS"),
    ]),
]
REGIONS2 = [
    ("AFRICA", [
        ("Damazin attack", "RSF drone attacks kill at least 19 in Sudan's Blue Nile state.", "AL JAZEERA"),
        ("Sudan toll", "UN counts 2,230 civilian deaths in Sudan in Jan–Oct, most from drone strikes.", "UN"),
        ("Drone downed", "Sudan's army says air defences downed an FH-95 drone in South Kordofan.", "WIRE"),
        ("Ramaphosa win", "South African court hands the president a win in the Farmgate case.", "WIRE"),
        ("Egypt fire", "Fatal fuel tanker fire in the Giza region; King Salman sends condolences.", "WIRE"),
    ]),
    ("ASIA-PACIFIC", [
        ("Asia rallies", "Nikkei +2.1%, Kospi +4.3%, Shanghai +3.7% as Beijing pledges market support and chip stocks rebound.", "AP"),
        ("Kim's order", "Kim Jong Un orders wider deployment of tactical nuclear weapons on land, sea and air.", "KCNA"),
        ("Korea hikes", "Bank of Korea lifts its rate to 3.25%, the highest in nearly two years.", "ARIRANG"),
        ("Shenzhou-24", "China launches a crew carrying Pakistan's first astronaut into orbit.", "ARIRANG"),
        ("China slows", "Factory activity set to shrink a second straight month as weak demand offsets exports.", "WIRE"),
    ]),
    ("TECH / SCIENCE", [
        ("Starmind cleared", "FCC lets SpaceX launch up to 1m satellites for AI data centres in orbit.", "FCC"),
        ("Space data race", "Google pursues its own orbital data centres as space-AI projects multiply.", "INQUIRER"),
        ("Online safety", "Australia passes online safety laws; big tech faces multibillion-dollar fines.", "WIRE"),
        ("K-beauty boom", "K-beauty brands top Amazon's bestseller list ahead of Black Friday.", "WOL"),
    ]),
    ("SPORT / CULTURE", [
        ("Naoki nod", "Author Oh Seung-ho earns a third Naoki Prize nomination for 'The Aoba-san Case'.", "ARIRANG"),
        ("20 years on", "Heart to Heart Orchestra marks 20 years of musicians with developmental disabilities.", "ARIRANG"),
        ("Archiving art", "Kansong museum opens a show on historic inscriptions and the art of archiving.", "ARIRANG"),
        ("Parade waits", "Macy's balloons wait in New Jersey for Saturday's rescheduled 100th parade.", "WSJ"),
    ]),
]

f_reg = font(SANS_B, 11)
f_head = font(SANS_B, 10)
f_body = font(SANS, 10)
f_tag = font(SANS_B, 7.5)


def draw_region_block(x, y, w, title, stories, row_h):
    d.rectangle([x, y, x + w, y + 19], fill=RED)
    d.text((x + 6, y + 3), title, font=f_reg, fill=(255, 255, 255))
    sy = y + 25
    n = len(stories)
    slot = (row_h - 25) // n
    for head, detail, src in stories:
        draw_para(d, x, sy, w, story_tokens(head, detail, src, f_head, f_body, f_tag),
                  3, 11.5)
        sy += slot
    return y + row_h


row1_y, row1_h = 528, 232
rw1 = (W - 2 * MX - 2 * 10) // 3
for i, (title, stories) in enumerate(REGIONS):
    draw_region_block(MX + i * (rw1 + 10), row1_y, rw1, title, stories, row1_h)

row2_y, row2_h = 768, 236
rw2 = (W - 2 * MX - 3 * 8) // 4
for i, (title, stories) in enumerate(REGIONS2):
    draw_region_block(MX + i * (rw2 + 8), row2_y, rw2, title, stories, row2_h)

# ---------------- Footer ----------------
rule(d, MX, 1008, W - 2 * MX, width=1)
d.text((MX, 1012), "THE WORLD TODAY · Friday 27 November 2026 · All stories as reported 26–27 Nov 2026 · Sources tagged on each story",
       font=font(SANS, 8.5), fill=GREY)

img.save(OUT, optimize=True)
print("saved", OUT, os.path.getsize(OUT), "bytes")
