import math
import random

from covers_art import GOLD, SOFT, FAINT, afill, aline, line, rect, ellipse, poly, dot, bust, window_grid


def boardroom(d, cx, cy, accent, seed):
    random.seed(seed)
    # tall windows behind
    for x in (430, 650, 870, 1090):
        rect(d, (x, 900, x + 120, 1320), outline=SOFT, width=2)
        line(d, (x + 60, 900, x + 60, 1320), fill=FAINT, width=1)
        line(d, (x, 1110, x + 120, 1110), fill=FAINT, width=1)
    # hanging lights
    for x in (520, 700, 880, 1060):
        line(d, (x, 760, x, 940), fill=SOFT, width=1)
        ellipse(d, (x - 26, 940, x + 26, 980), outline=GOLD, width=2, fill=afill(accent, 70))
    # table
    rect(d, (360, 1400, 1240, 1510), outline=GOLD, width=3, fill=afill(accent, 32), radius=55)
    line(d, (390, 1435, 1210, 1435), fill=SOFT, width=1)
    # six chairs and heads
    positions = [(430, 1360), (590, 1350), (750, 1345), (910, 1345), (1070, 1350), (1230, 1360)]
    for i, (x, y) in enumerate(positions):
        rect(d, (x - 34, y, x + 34, y + 70), outline=SOFT, width=2, fill=afill(accent, 45), radius=12)
        dot(d, (x, y - 8), 15, fill=aline(accent, 180))
    # floor line
    line(d, (300, 1590, 1300, 1590), fill=SOFT, width=2)


def brick_cradle(d, cx, cy, accent, seed):
    # cradle
    rim = [(310, 1330), (800, 1465), (1290, 1330)]
    # use a sampled quadratic curve
    def q(p0, p1, p2, n=120):
        out = []
        for i in range(n + 1):
            t = i / n
            out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0],
                        (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]))
        return out
    r1 = q((310, 1330), (800, 1465), (1290, 1330))
    r2 = q((310, 1330), (800, 1395), (1290, 1330))
    line(d, r1, GOLD, 5)
    line(d, r2, SOFT, 2)
    line(d, q((385, 1415), (800, 1565), (1215, 1415)), GOLD, 4)
    line(d, q((425, 1460), (800, 1605), (1175, 1460)), SOFT, 2)
    line(d, q((310, 1330), (292, 1270), (305, 1210), 60), GOLD, 4)
    line(d, q((1290, 1330), (1308, 1270), (1295, 1210), 60), GOLD, 4)
    dot(d, (305, 1209), 7, GOLD)
    dot(d, (1295, 1209), 7, GOLD)
    for x in (420, 520, 620, 720, 800, 880, 980, 1080, 1180):
        t = (x - 310) / 980
        yt = 1330 + 70 * math.sin(math.pi * t)
        yb = 1415 + 95 * math.sin(math.pi * t)
        line(d, (x, yt + 8, x, yb - 4), FAINT, 2)
    # brick body
    rect(d, (570, 1235, 1030, 1435), outline=GOLD, width=3, fill=afill(accent, 80), radius=8)
    line(d, (590, 1260, 1010, 1260), fill=(255, 235, 210, 60), width=2)
    for y in range(1280, 1420, 22):
        line(d, (590, y, 1010, y), fill=(0, 0, 0, 22), width=1)
    # T watermark
    line(d, (730, 1305, 870, 1305), fill=(232, 216, 180, 55), width=6)
    line(d, (800, 1305, 800, 1390), fill=(232, 216, 180, 55), width=6)


def skyline(d, cx, cy, accent, seed):
    random.seed(seed)
    # distant tower
    rect(d, (735, 870, 865, 1450), outline=SOFT, width=2, fill=afill(accent, 26))
    window_grid(d, (745, 900, 855, 1420), 4, 14, FAINT, 1)
    line(d, (800, 810, 800, 870), fill=GOLD, width=2)
    # row houses
    widths = [150, 180, 140, 210, 160, 190, 150]
    x = 300
    heights = [170, 220, 190, 260, 205, 235, 180]
    for i, (w, h) in enumerate(zip(widths, heights)):
        top = 1590 - h
        rect(d, (x, top, x + w, 1590), outline=GOLD, width=2, fill=afill(accent, 20 + (i % 3) * 12))
        # roof
        line(d, (x - 10, top, x + w / 2, top - 48, x + w + 10, top), fill=GOLD, width=3)
        # windows
        cols = max(2, w // 55)
        for c in range(cols):
            wx = x + 20 + c * (w - 40) / max(1, cols - 1)
            rect(d, (wx - 11, top + 45, wx + 11, top + 85), outline=SOFT, width=1)
            rect(d, (wx - 11, top + 110, wx + 11, top + 150), outline=SOFT, width=1)
        # door
        rect(d, (x + w / 2 - 18, 1530, x + w / 2 + 18, 1590), outline=SOFT, width=2, fill=afill(accent, 80))
        x += w + 14
    line(d, (260, 1595, 1340, 1595), fill=SOFT, width=2)


def gate(d, cx, cy, accent, seed):
    # pillars
    for x in (430, 1090):
        rect(d, (x, 1020, x + 80, 1600), outline=GOLD, width=3, fill=afill(accent, 35))
        rect(d, (x - 14, 980, x + 94, 1025), outline=GOLD, width=3, fill=afill(accent, 55))
        for y in range(1050, 1580, 60):
            line(d, (x + 8, y, x + 72, y), fill=FAINT, width=1)
    # arch
    arch = []
    for i in range(61):
        t = i / 60
        x = 510 + 500 * t
        y = 1020 - 180 * math.sin(math.pi * t)
        arch.append((x, y))
    line(d, arch, GOLD, 4)
    # bars
    for x in range(570, 1040, 55):
        top = 1020 - 180 * math.sin(math.pi * (x - 510) / 500)
        line(d, (x, top + 12, x, 1600), fill=SOFT, width=2)
    # gate line and lock
    line(d, (510, 1430, 1030, 1430), fill=GOLD, width=3)
    dot(d, (770, 1430), 10, fill=aline(accent, 230))
    # path
    line(d, (770, 1600, 620, 1740), fill=FAINT, width=2)
    line(d, (770, 1600, 920, 1740), fill=FAINT, width=2)


def broken_column(d, cx, cy, accent, seed):
    # base
    rect(d, (600, 1560, 1000, 1650), outline=GOLD, width=3, fill=afill(accent, 35))
    rect(d, (650, 1500, 950, 1565), outline=SOFT, width=2)
    # lower column
    rect(d, (700, 1190, 900, 1505), outline=GOLD, width=3, fill=afill(accent, 28))
    for y in range(1210, 1490, 38):
        line(d, (715, y, 885, y), fill=FAINT, width=1)
    # jagged break
    jag = [(700, 1190), (735, 1145), (770, 1175), (805, 1120), (840, 1160), (875, 1130), (900, 1190)]
    line(d, jag, GOLD, 4)
    # falling upper piece, tilted
    top = [(735, 1040), (905, 980), (960, 1120), (790, 1180)]
    poly(d, top, outline=GOLD, width=3, fill=afill(accent, 40))
    line(d, (770, 1050, 925, 1005), fill=SOFT, width=1)
    line(d, (790, 1080, 945, 1035), fill=SOFT, width=1)
    # dust / small fragments
    random.seed(seed)
    for _ in range(18):
        x = random.randrange(600, 1000)
        y = random.randrange(1080, 1300)
        dot(d, (x, y), random.randrange(2, 5), fill=SOFT)


def academy(d, cx, cy, accent, seed):
    # roof
    line(d, (430, 1080, 800, 900, 1170, 1080), fill=GOLD, width=4)
    rect(d, (450, 1080, 1150, 1600), outline=GOLD, width=3, fill=afill(accent, 24))
    # three arched windows
    for i, x in enumerate((530, 720, 910)):
        rect(d, (x, 1160, x + 120, 1380), outline=SOFT, width=2)
        # arch top
        d.arc((x, 1120, x + 120, 1240), 180, 360, fill=GOLD, width=3)
        line(d, (x + 60, 1160, x + 60, 1380), fill=FAINT, width=1)
        line(d, (x, 1280, x + 120, 1280), fill=FAINT, width=1)
    # door
    rect(d, (745, 1430, 855, 1600), outline=GOLD, width=3, fill=afill(accent, 80))
    line(d, (800, 1430, 800, 1600), fill=SOFT, width=1)
    # steps
    for i in range(4):
        line(d, (720 - i * 18, 1600 + i * 12, 880 + i * 18, 1600 + i * 12), fill=SOFT, width=2)
    # small lamp
    line(d, (800, 1030, 800, 1100), fill=SOFT, width=1)
    dot(d, (800, 1110), 8, fill=aline(accent, 230))


def mirror(d, cx, cy, accent, seed):
    # ornate frame
    ellipse(d, (500, 900, 1100, 1500), outline=GOLD, width=6)
    ellipse(d, (530, 930, 1070, 1470), outline=SOFT, width=2)
    # crown ornament
    line(d, (700, 880, 800, 830, 900, 880), fill=GOLD, width=3)
    dot(d, (800, 820), 7, fill=GOLD)
    # reflection lines
    for i in range(7):
        x = 580 + i * 65
        line(d, (x, 1000, x + 90, 1400), fill=(*accent, 55), width=2)
    # head-and-shoulders reflection
    ellipse(d, (735, 1085, 865, 1235), outline=GOLD, width=4, fill=afill(accent, 58))
    d.arc((748, 1085, 852, 1155), 180, 360, fill=SOFT, width=2)
    d.rectangle((780, 1220, 820, 1280), fill=afill(accent, 58))
    d.arc((670, 1250, 930, 1460), 180, 360, fill=GOLD, width=4)
    # crack
    crack = [(760, 980), (790, 1100), (740, 1190), (820, 1300), (770, 1410)]
    line(d, crack, (232, 216, 180, 170), 2)
    line(d, [(790, 1100), (860, 1120)], fill=(232, 216, 180, 120), width=1)


def ledger(d, cx, cy, accent, seed):
    # open book
    left = [(300, 1100), (770, 1160), (770, 1540), (300, 1470)]
    right = [(830, 1160), (1300, 1100), (1300, 1470), (830, 1540)]
    poly(d, left, outline=GOLD, width=3, fill=afill(accent, 22))
    poly(d, right, outline=GOLD, width=3, fill=afill(accent, 22))
    line(d, (800, 1140, 800, 1550), fill=GOLD, width=4)
    # red lines and numbers
    for side in (0, 1):
        x0 = 350 if side == 0 else 850
        x1 = 720 if side == 0 else 1250
        for i in range(9):
            y = 1200 + i * 34
            line(d, (x0, y, x1, y + (8 if side == 0 else -8)), fill=(*accent, 120), width=1)
        for i in range(5):
            x = x0 + 45 + i * 62
            dot(d, (x, 1260), 3, fill=SOFT)
    # pen
    line(d, (1010, 1010, 1160, 1130), fill=GOLD, width=5)
    line(d, (1160, 1130, 1180, 1100), fill=GOLD, width=2)


def house(d, cx, cy, accent, seed):
    # blueprint house
    line(d, (420, 1320, 800, 980, 1180, 1320), fill=GOLD, width=4)
    rect(d, (470, 1320, 1130, 1610), outline=GOLD, width=3, fill=afill(accent, 24))
    # roof lines
    for i in range(4):
        line(d, (500 + i * 75, 1300 - i * 55, 1100 - i * 75, 1300 - i * 55), fill=FAINT, width=1)
    # door
    rect(d, (750, 1450, 850, 1610), outline=GOLD, width=3, fill=afill(accent, 75))
    dot(d, (835, 1530), 4, fill=GOLD)
    # windows
    for x in (540, 930):
        rect(d, (x, 1390, x + 100, 1480), outline=SOFT, width=2)
        line(d, (x + 50, 1390, x + 50, 1480), fill=FAINT, width=1)
        line(d, (x, 1435, x + 100, 1435), fill=FAINT, width=1)
    # sold sign
    rect(d, (950, 1500, 1180, 1575), outline=GOLD, width=2, fill=afill(accent, 55), radius=4)
    line(d, (980, 1538, 1150, 1538), fill=(232, 216, 180, 180), width=3)
    line(d, (1000, 1558, 1130, 1558), fill=SOFT, width=2)
    # ground
    line(d, (380, 1615, 1220, 1615), fill=SOFT, width=2)


def trucks(d, cx, cy, accent, seed):
    # banner
    line(d, (360, 1030, 1240, 1030), fill=SOFT, width=1)
    line(d, (360, 1060, 1240, 1060), fill=SOFT, width=1)
    for x in (430, 800, 1170):
        dot(d, (x, 1045), 4, fill=GOLD)
    # three trucks
    for i, x in enumerate((330, 660, 990)):
        y = 1330 + (i % 2) * 18
        rect(d, (x, y, x + 250, y + 120), outline=GOLD, width=3, fill=afill(accent, 30), radius=10)
        rect(d, (x + 250, y + 40, x + 330, y + 120), outline=GOLD, width=3, fill=afill(accent, 50), radius=8)
        # windows
        rect(d, (x + 268, y + 52, x + 316, y + 88), outline=SOFT, width=1, fill=afill(accent, 70))
        # wheels
        for wx in (x + 55, x + 190, x + 285):
            ellipse(d, (wx - 24, y + 100, wx + 24, y + 148), outline=GOLD, width=3, fill=(13, 11, 9, 255))
            dot(d, (wx, y + 124), 7, fill=SOFT)
        # name stripe
        line(d, (x + 20, y + 55, x + 225, y + 55), fill=(*accent, 120), width=2)
    line(d, (260, 1540, 1340, 1540), fill=SOFT, width=2)


def tower(d, cx, cy, accent, seed):
    # stepped tower
    rect(d, (640, 1000, 960, 1650), outline=GOLD, width=3, fill=afill(accent, 24))
    rect(d, (690, 860, 910, 1005), outline=GOLD, width=3, fill=afill(accent, 34))
    rect(d, (735, 760, 865, 865), outline=GOLD, width=3, fill=afill(accent, 44))
    line(d, (800, 690, 800, 760), fill=GOLD, width=4)
    # windows
    window_grid(d, (660, 1030, 940, 1620), 7, 18, FAINT, 1)
    window_grid(d, (705, 885, 895, 990), 5, 3, FAINT, 1)
    # accent lit windows
    random.seed(seed)
    for _ in range(28):
        x = random.randrange(665, 930)
        y = random.randrange(1040, 1610)
        rect(d, (x, y, x + 18, y + 10), outline=None, width=0, fill=(*accent, 85))
    # base
    rect(d, (560, 1640, 1040, 1690), outline=GOLD, width=3, fill=afill(accent, 40))
    line(d, (480, 1695, 1120, 1695), fill=SOFT, width=2)
    # crown-like antenna
    for x in (760, 800, 840):
        line(d, (x, 760, x, 720), fill=SOFT, width=1)


def chess(d, cx, cy, accent, seed):
    # board
    rect(d, (480, 1280, 1120, 1600), outline=GOLD, width=3, fill=afill(accent, 18))
    for i in range(8):
        for j in range(8):
            if (i + j) % 2 == 0:
                x0 = 480 + i * 80
                y0 = 1280 + j * 40
                rect(d, (x0, y0, x0 + 80, y0 + 40), outline=None, width=0, fill=(*accent, 35))
    # king
    line(d, (680, 1280, 680, 1080), fill=GOLD, width=4)
    line(d, (650, 1110, 710, 1110), fill=GOLD, width=4)
    line(d, (665, 1095, 695, 1095), fill=GOLD, width=4)
    poly(d, [(650, 1280), (680, 1210), (710, 1280)], outline=GOLD, width=3, fill=afill(accent, 50))
    # knight (simplified)
    line(d, (900, 1280, 900, 1130), fill=GOLD, width=4)
    line(d, (870, 1280, 930, 1280), fill=GOLD, width=4)
    poly(d, [(870, 1160), (900, 1090), (945, 1120), (930, 1180)], outline=GOLD, width=3, fill=afill(accent, 55))
    # fallen piece
    ellipse(d, (1040, 1510, 1100, 1570), outline=SOFT, width=2)
    line(d, (1070, 1510, 1070, 1470), fill=SOFT, width=2)


def hotel(d, cx, cy, accent, seed):
    # facade
    rect(d, (450, 980, 1150, 1610), outline=GOLD, width=3, fill=afill(accent, 22))
    # roof sign
    rect(d, (560, 900, 1040, 980), outline=GOLD, width=3, fill=afill(accent, 40))
    line(d, (600, 940, 1000, 940), fill=(232, 216, 180, 170), width=4)
    # sign post
    line(d, (800, 980, 800, 1020), fill=GOLD, width=3)
    # windows
    for row in range(4):
        for col in range(5):
            x = 520 + col * 120
            y = 1050 + row * 110
            rect(d, (x, y, x + 72, y + 72), outline=SOFT, width=2)
            if (row + col) % 3 == 0:
                rect(d, (x + 4, y + 4, x + 68, y + 68), outline=None, width=0, fill=(*accent, 55))
    # awning
    line(d, (490, 1500, 1110, 1500), fill=GOLD, width=4)
    for x in range(500, 1100, 60):
        line(d, (x, 1500, x + 30, 1540), fill=SOFT, width=2)
    # door
    rect(d, (730, 1540, 870, 1610), outline=GOLD, width=3, fill=afill(accent, 70))
    # steps
    line(d, (690, 1610, 910, 1610), fill=SOFT, width=2)
    line(d, (660, 1630, 940, 1630), fill=FAINT, width=2)


def mirror_hall(d, cx, cy, accent, seed):
    # row of tall mirror panels
    for i, x in enumerate((360, 540, 720, 900, 1080)):
        top = 950 + abs(i - 2) * 35
        rect(d, (x, top, x + 150, 1620), outline=GOLD, width=3, fill=afill(accent, 20))
        line(d, (x + 20, top + 30, x + 130, top + 30), fill=SOFT, width=1)
        # reflection
        line(d, (x + 30, top + 80, x + 120, 1540), fill=(*accent, 50), width=2)
        line(d, (x + 120, top + 100, x + 40, 1560), fill=(*accent, 35), width=1)
    # central reflection
    bust(d, 800, 1080, accent, 42, 105, 150)
    # floor
    line(d, (300, 1625, 1300, 1625), fill=SOFT, width=2)


def newspaper(d, cx, cy, accent, seed):
    # stacked papers
    for i in range(3):
        x0 = 420 - i * 18
        y0 = 1040 + i * 22
        rect(d, (x0, y0, x0 + 760, y0 + 560), outline=FAINT, width=2, fill=(13, 11, 9, 255))
    # front page
    rect(d, (420, 1040, 1180, 1600), outline=GOLD, width=3, fill=afill(accent, 18))
    # masthead
    line(d, (470, 1100, 1130, 1100), fill=GOLD, width=4)
    line(d, (470, 1135, 1130, 1135), fill=SOFT, width=1)
    # headline blocks
    line(d, (470, 1190, 1020, 1190), fill=(232, 216, 180, 190), width=12)
    line(d, (470, 1225, 940, 1225), fill=(232, 216, 180, 150), width=9)
    # image box
    rect(d, (470, 1270, 760, 1460), outline=SOFT, width=2, fill=afill(accent, 45))
    line(d, (490, 1440, 740, 1290), fill=(*accent, 100), width=2)
    # columns
    for x in (800, 990):
        for i in range(8):
            y = 1270 + i * 30
            line(d, (x, y, x + 160, y), fill=FAINT, width=1)
    # fold shadow
    line(d, (800, 1040, 800, 1600), fill=(0, 0, 0, 55), width=10)


def throne(d, cx, cy, accent, seed):
    # high-backed chair
    rect(d, (620, 980, 980, 1600), outline=GOLD, width=4, fill=afill(accent, 30), radius=18)
    rect(d, (670, 1030, 930, 1450), outline=SOFT, width=2, fill=afill(accent, 25), radius=12)
    # arms
    rect(d, (560, 1260, 660, 1370), outline=GOLD, width=3, fill=afill(accent, 45), radius=10)
    rect(d, (940, 1260, 1040, 1370), outline=GOLD, width=3, fill=afill(accent, 45), radius=10)
    # seat
    rect(d, (600, 1450, 1000, 1540), outline=GOLD, width=3, fill=afill(accent, 55), radius=12)
    # legs
    for x in (630, 950):
        rect(d, (x, 1540, x + 28, 1640), outline=GOLD, width=3, fill=afill(accent, 50))
    # crown above
    crown = [(700, 940), (720, 860), (770, 910), (800, 830), (830, 910), (880, 860), (900, 940)]
    poly(d, crown, outline=GOLD, width=3, fill=afill(accent, 55))
    for x in (720, 800, 880):
        dot(d, (x, 870), 4, fill=GOLD)
    # dais
    line(d, (520, 1650, 1080, 1650), fill=SOFT, width=3)
    line(d, (480, 1680, 1120, 1680), fill=FAINT, width=2)


def ring(d, cx, cy, accent, seed):
    # paper
    rect(d, (500, 1100, 1100, 1600), outline=GOLD, width=3, fill=afill(accent, 20))
    for i in range(7):
        line(d, (550, 1180 + i * 42, 1050, 1180 + i * 42), fill=FAINT, width=1)
    line(d, (550, 1500, 850, 1500), fill=(*accent, 150), width=2)
    # two rings
    ellipse(d, (590, 1180, 790, 1380), outline=GOLD, width=6)
    ellipse(d, (710, 1180, 910, 1380), outline=GOLD, width=6)
    # diamond on one ring
    poly(d, [(750, 1160), (775, 1120), (800, 1160), (775, 1195)], outline=GOLD, width=2, fill=afill(accent, 80))
    # pen
    line(d, (900, 1480, 1040, 1360), fill=GOLD, width=5)
    line(d, (1040, 1360, 1060, 1340), fill=GOLD, width=2)


def chips(d, cx, cy, accent, seed):
    random.seed(seed)
    # table arc
    line(d, (340, 1540, 1260, 1540), fill=SOFT, width=3)
    # stacks of chips
    for i, (x, n) in enumerate(((500, 6), (620, 9), (740, 5), (980, 7), (1100, 4))):
        for j in range(n):
            y = 1510 - j * 26
            ellipse(d, (x - 55, y - 18, x + 55, y + 18), outline=GOLD, width=2, fill=afill(accent, 45 + (j % 2) * 20))
            line(d, (x - 35, y, x + 35, y), fill=SOFT, width=1)
    # cards
    for i, angle in enumerate((-12, 8)):
        x0 = 800 + i * 55
        y0 = 1190 + i * 18
        card = [(x0, y0), (x0 + 150, y0 + 20), (x0 + 120, y0 + 230), (x0 - 30, y0 + 210)]
        poly(d, card, outline=GOLD, width=3, fill=afill(accent, 25))
        line(d, (x0 + 20, y0 + 60, x0 + 110, y0 + 75), fill=SOFT, width=2)
        line(d, (x0 + 10, y0 + 100, x0 + 100, y0 + 115), fill=FAINT, width=1)
    # scattered chips
    for _ in range(10):
        x = random.randrange(420, 1180)
        y = random.randrange(1450, 1560)
        ellipse(d, (x - 22, y - 8, x + 22, y + 8), outline=SOFT, width=1, fill=afill(accent, 55))


def tape(d, cx, cy, accent, seed):
    # recorder body
    rect(d, (420, 1180, 1180, 1580), outline=GOLD, width=4, fill=afill(accent, 28), radius=18)
    rect(d, (470, 1230, 1130, 1490), outline=SOFT, width=2, fill=(13, 11, 9, 255), radius=10)
    # reels
    for x in (640, 960):
        ellipse(d, (x - 110, 1250, x + 110, 1470), outline=GOLD, width=4)
        ellipse(d, (x - 26, 1334, x + 26, 1386), outline=SOFT, width=2)
        for a in range(6):
            ang = a * math.pi / 3
            line(d, (x, 1360, x + 80 * math.cos(ang), 1360 + 80 * math.sin(ang)), fill=SOFT, width=2)
    # tape path
    line(d, (750, 1300, 850, 1300), fill=(*accent, 180), width=3)
    line(d, (750, 1420, 850, 1420), fill=(*accent, 180), width=3)
    # buttons
    for i, x in enumerate((520, 590, 660, 730, 800)):
        rect(d, (x, 1510, x + 44, 1545), outline=SOFT, width=2, fill=afill(accent, 70), radius=5)
    # cable
    line(d, (1180, 1380, 1280, 1450, 1320, 1600), fill=SOFT, width=2)


def helicopter(d, cx, cy, accent, seed):
    # city grid below
    for i in range(6):
        x = 360 + i * 150
        rect(d, (x, 1430, x + 110, 1650), outline=FAINT, width=1, fill=afill(accent, 18))
        window_grid(d, (x + 8, 1445, x + 102, 1635), 3, 6, FAINT, 1)
    # helicopter body
    ellipse(d, (650, 1130, 930, 1260), outline=GOLD, width=4, fill=afill(accent, 45))
    # cockpit
    ellipse(d, (850, 1145, 960, 1235), outline=GOLD, width=3, fill=afill(accent, 65))
    # tail
    line(d, (650, 1195, 470, 1160), fill=GOLD, width=5)
    line(d, (470, 1160, 430, 1100), fill=GOLD, width=3)
    line(d, (430, 1100, 390, 1110), fill=GOLD, width=2)
    # rotors
    line(d, (790, 1130, 790, 1040), fill=GOLD, width=3)
    line(d, (640, 1040, 940, 1040), fill=GOLD, width=4)
    line(d, (610, 1030, 970, 1030), fill=SOFT, width=1)
    # skids
    line(d, (680, 1260, 660, 1310, 880, 1310, 900, 1260), fill=GOLD, width=3)
    # searchlight
    line(d, (930, 1230, 1040, 1430), fill=(*accent, 50), width=2)
    line(d, (900, 1230, 980, 1430), fill=(*accent, 35), width=2)
